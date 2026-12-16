"""Audit report economics as physical dispatch lead time changes."""

import json
import sys
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.gnn_supply_chains.binding import FIXTURE, load_config  # noqa: E402
from src.gnn_supply_chains.orders import STAGES, demand_events  # noqa: E402
from src.gnn_supply_chains.pipeline import replay  # noqa: E402
from src.gnn_supply_chains.policies import Policy  # noqa: E402
from src.gnn_supply_chains.simulation import score  # noqa: E402

SEEDS = range(100, 132)
DELAYS = (1, 2, 3, 4)
ZERO = (0,) * len(STAGES)


def with_delay(config, delay):
    """Retain initial receipts at their original weeks when the clock permits."""
    rows = config.initial_pipeline + (config.initial_outbound,)
    kept = rows[: delay - 1]
    final = tuple(map(sum, zip(*rows[delay - 1 :], strict=True))) if delay <= len(rows) else ZERO
    pipeline = kept + (ZERO,) * (delay - 1 - len(kept))
    return replace(config, delivery_delay=delay, initial_pipeline=pipeline, initial_outbound=final)


def audit(demand, ledger, initial_goods):
    physical = initial_goods
    unsold = 0
    max_residual = 0
    for requested, row in zip(demand, ledger, strict=True):
        physical += row["production"] - row["customer_deliveries"]
        unsold += requested - row["customer_deliveries"]
        max_residual = max(
            max_residual,
            abs(sum(row["on_hand"]) + row["in_transit"] - physical),
            abs(row["backlog"][0] - unsold),
        )
    if max_residual:
        raise ValueError("Physical goods or customer commitments failed to balance")
    return {
        "final_goods": physical,
        "final_customer_backlog": unsold,
        "max_ledger_residual": max_residual,
    }


def pair(config, demand):
    arms = {}
    order_digests = {}
    for key, enabled in (("masked", False), ("report", True)):
        public, truth = replay(config, demand, Policy.BELIEF, enabled)
        quantities = [
            [desk["decision"]["quantity"] for desk in frame["desks"]] for frame in public["frames"]
        ]
        order_digests[key] = sha256(json.dumps(quantities).encode()).hexdigest()
        scores = score(config, demand, public, truth)
        cost = scores["costs"]
        arms[key] = {
            **audit(demand, truth["ledger"], truth["initial_goods"]),
            "holding": cost["holding"],
            "backlog": cost["backlog"],
            "report_fees": cost["reporting"],
            "total": scores["total_cost"],
            "immediate": scores["immediate_customer_units"],
            "factory_variance_ratio": scores["variance_ratio"][-1],
        }
    delta = {key: arms["report"][key] - arms["masked"][key] for key in arms["report"]}
    return {
        "requested": sum(demand[config.warmup :]),
        "arms": arms,
        "delta": delta,
        "order_trajectory_sha256": order_digests,
    }


def interval(values):
    rng = Random(1945)
    estimates = sorted(mean(rng.choices(values, k=len(values))) for _ in range(2000))
    return [estimates[49], estimates[1949]]


def study():
    config = replace(load_config(FIXTURE), demand_jitter=1)
    paths = {seed: demand_events(config, seed) for seed in SEEDS}
    series = []
    order_controls = {}
    for delay in DELAYS:
        scenario = with_delay(config, delay)
        rows = [{"seed": seed, **pair(scenario, demand)} for seed, demand in paths.items()]
        for row in rows:
            digests = row["order_trajectory_sha256"]
            if order_controls.setdefault(row["seed"], digests) != digests:
                raise ValueError("Physical delay changed an order trajectory")
        deltas = {
            key: [row["delta"][key] for row in rows]
            for key in ("total", "holding", "backlog", "immediate")
        }
        total = deltas["total"]
        net_saving = -mean(deltas["holding"]) - mean(deltas["backlog"])
        count = mean(row["arms"]["report"]["report_fees"] for row in rows) / config.report_price
        series.append(
            {
                "delay_weeks": delay,
                "rows": rows,
                "reports_per_path": count,
                "mean_immediate_fill_rate": {
                    arm: mean(row["arms"][arm]["immediate"] / row["requested"] for row in rows)
                    for arm in ("masked", "report")
                },
                "mean_delta": {key: mean(values) for key, values in deltas.items()},
                "mean_total_delta_bootstrap_95": interval(total),
                "mean_immediate_delta_bootstrap_95": interval(deltas["immediate"]),
                "signed_break_even_fee": net_saving / count,
                "reported_and_service_improved_paths": sum(
                    row["delta"]["total"] < 0 and row["delta"]["immediate"] >= 0 for row in rows
                ),
            }
        )
    return {
        "schema": "gnn-supply-chains/lead-time-extension-v1",
        "analysis": "Report access minus masked reporting, paired by demand realization.",
        "seeds": list(SEEDS),
        "report_interval_weeks": config.report_cycle,
        "report_fee": config.report_price,
        "coverage_target_weeks": config.cover_weeks,
        "demand_paths": paths,
        "series": series,
        "plot": {
            "title": "Report cost under physical shipment delays",
            "unit": "simulation credits per path",
            "labels": [f"{delay} wk" for delay in DELAYS],
            "values": [row["mean_delta"]["total"] for row in series],
            "caption": "Mean report-access minus masked-report cost at fixed target coverage. "
            "Each difference pairs identical customer demand. Positive values favor masking.",
        },
    }


def recompute():
    return (json.dumps(study(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


if __name__ == "__main__":
    (ROOT / "evidence/extension.json").write_bytes(recompute())
