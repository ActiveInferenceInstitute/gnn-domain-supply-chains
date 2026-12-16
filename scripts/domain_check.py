"""Isolate the phase of periodic retailer reports at matched purchase counts."""

import sys
from dataclasses import replace
from itertools import product
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.gnn_supply_chains.binding import FIXTURE, load_config  # noqa: E402
from src.gnn_supply_chains.orders import STAGES, demand_events, json_bytes  # noqa: E402
from src.gnn_supply_chains.pipeline import replay  # noqa: E402
from src.gnn_supply_chains.policies import Policy  # noqa: E402
from src.gnn_supply_chains.simulation import score  # noqa: E402

INTERVAL = 4
FIRST = 5
BLOCKS = 12
SEEDS = tuple(range(200, 224))


def calendar(phase):
    if phase not in range(INTERVAL):
        raise ValueError("Purchase phase must be in the four-week block")
    return frozenset(FIRST + phase + INTERVAL * block for block in range(BLOCKS))


def measure(config, demand, weeks):
    public, truth = replay(config, demand, Policy.BELIEF, bool(weeks), report_weeks=weeks)
    expected = sorted(product(weeks, range(1, len(STAGES))))
    actual = sorted((row["source_week"], row["stage"]) for row in truth["reports"])
    if actual != expected or any(
        row["delivered_week"] != row["source_week"] + config.message_delay
        or row["quantity"] != demand[row["source_week"] - 1]
        for row in truth["reports"]
    ):
        raise ArithmeticError("Report count, source or delay failed to match the assigned calendar")
    scores = score(config, demand, public, truth)
    fees = scores["costs"]["reporting"]
    if fees != config.report_price * len(expected):
        raise ArithmeticError("Purchase fees failed to reconcile")
    return {
        "reports": len(expected),
        "fees": fees,
        "operating_cost": scores["total_cost"] - fees,
        "total_cost": scores["total_cost"],
        "immediate_customer_units": scores["immediate_customer_units"],
    }


def study():
    config = replace(load_config(FIXTURE), weeks=FIRST + INTERVAL * BLOCKS, demand_jitter=1)
    rows = []
    for seed in SEEDS:
        demand = demand_events(config, seed)
        masked = measure(config, demand, frozenset())
        phases = [measure(config, demand, calendar(phase)) for phase in range(INTERVAL)]
        rows.append({"seed": seed, "masked": masked, "phase": phases})
    by_phase = []
    for phase in range(INTERVAL):
        weeks = calendar(phase)
        by_phase.append({
            "phase": phase,
            "source_weeks": sorted(weeks),
            "first_post_step_report_delivery_week": (
                min(week for week in weeks if week >= config.change_week) + config.message_delay
            ),
            "mean_cost_delta": mean(r["phase"][phase]["total_cost"] - r["masked"]["total_cost"] for r in rows),
            "mean_operating_delta": mean(r["phase"][phase]["operating_cost"] - r["masked"]["operating_cost"] for r in rows),
            "mean_immediate_units_delta": mean(
                r["phase"][phase]["immediate_customer_units"] - r["masked"]["immediate_customer_units"]
                for r in rows
            ),
        })
    best = min(by_phase, key=lambda row: row["mean_cost_delta"])
    worst = max(by_phase, key=lambda row: row["mean_cost_delta"])
    return {
        "schema": "gnn-supply-chains/matched-purchase-phase-v1",
        "question": "Does moving a four-week reporting calendar at equal purchase count change its cost and service?",
        "finding": (
            f"Report-minus-mask total cost ranged from {best['mean_cost_delta']:.2f} to "
            f"{worst['mean_cost_delta']:.2f} credits per path at equal fees."
        ),
        "limitation": (
            "The single demand step stays fixed. Each phase moves all pre- and post-step reports, "
            "so the first post-step arrival cannot by itself explain phase differences."
        ),
        "measures": {
            "warmup_weeks": config.warmup, "weeks": config.weeks, "change_week": config.change_week,
            "rows": rows, "by_phase": by_phase,
        },
    }


def recompute():
    return json_bytes(study())


if __name__ == "__main__":
    (ROOT / "evidence/domain-check.json").write_bytes(recompute())
