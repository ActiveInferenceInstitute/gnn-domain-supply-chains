"""Regenerate the paired four-stage synthetic development pilot."""

import sys
from dataclasses import asdict, replace
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.gnn_supply_chains.binding import FIXTURE, ROOT, check_model, load_config  # noqa: E402
from src.gnn_supply_chains.orders import json_bytes  # noqa: E402
from src.gnn_supply_chains.simulation import run  # noqa: E402

SEEDS = tuple(range(10))
PILOT_JITTER = 1
LABELS = {
    "base_stock": "Base stock",
    "forecast": "Forecast",
    "belief": "Belief + report",
    "belief_masked": "Belief only",
}


def panel(title: str, unit: str, values: list[float], caption: str) -> dict:
    return {
        "title": title,
        "unit": unit,
        "labels": list(LABELS.values()),
        "values": values,
        "caption": caption,
    }


def build() -> dict:
    fixture = load_config(FIXTURE)
    config = replace(fixture, demand_jitter=PILOT_JITTER)
    episodes = []
    for seed in SEEDS:
        public, full = run(config, seed, True)
        masked_public, masked = run(config, seed, False)
        if full["demand"] != masked["demand"] or public["runs"][:2] != masked_public["runs"][:2]:
            raise ValueError("Report ablation did not preserve demand and unaided policies")
        episodes.append(
            {
                "seed": seed,
                "demand": full["demand"],
                "conditions": {
                    key: {
                        "scores": row["scores"],
                        "peak_retailer_backlog": max(
                            entry["backlog"][0] for entry in row["ledger"]
                        ),
                        "initial_goods": row["initial_goods"],
                        "final_ledger": row["ledger"][-1],
                        "purchased_reports": len(row["reports"]),
                    }
                    for key, row in zip(LABELS, (*full["runs"], masked["runs"][-1]), strict=True)
                },
            }
        )
    summaries = {}
    for key in LABELS:
        sample = [episode["conditions"][key] for episode in episodes]
        scores = [row["scores"] for row in sample]
        summaries[key] = {
            "mean_cost": mean(row["total_cost"] for row in scores),
            "mean_immediate_fill": mean(row["immediate_fill_rate"] for row in scores),
            "mean_factory_variance_ratio": mean(row["variance_ratio"][-1] for row in scores),
            "mean_retailer_peak_backlog": mean(row["peak_retailer_backlog"] for row in sample),
            "mean_costs_by_component": {
                kind: mean(row["costs"][kind] for row in scores)
                for kind in ("holding", "backlog", "reporting")
            },
        }

    paired = {}
    for a, b in (("belief", "forecast"), ("belief", "belief_masked")):
        comparisons = {}
        for metric, index in (
            ("total_cost", None),
            ("immediate_fill_rate", None),
            ("variance_ratio", -1),
        ):
            values = []
            for episode in episodes:
                ax = episode["conditions"][a]["scores"][metric]
                bx = episode["conditions"][b]["scores"][metric]
                values.append(ax - bx if index is None else ax[index] - bx[index])
            comparisons[metric] = {
                "values": values,
                "mean": mean(values),
                "range": [min(values), max(values)],
            }
        paired[f"{a}_minus_{b}"] = comparisons

    _, example = run(fixture, 17)
    return {
        "title": "Order Amplification and Delayed Demand Reports in a Conserved Supply Chain",
        "short": "Delayed Supply-Chain Orders",
        "question": "How do local order forecasts and paid demand reports change upstream variability and service?",
        "findings": "The belief filter reduced order amplification relative to the adaptive forecast, while buying reports raised cost relative to the same filter without reports.",
        "limits": "The pilot covers one synthetic demand transition and a fixed delay regime, with no calibration to observed supply chains.",
        "panels": [
            panel(
                "Factory order amplification",
                "variance ratio",
                [row["mean_factory_variance_ratio"] for row in summaries.values()],
                "Factory orders were most variable relative to demand under the adaptive forecast.",
            ),
            panel(
                "Evaluated inventory costs",
                "simulation credits",
                [row["mean_cost"] for row in summaries.values()],
                "Base stock incurred the lowest cost alongside a lower immediate fill rate.",
            ),
            panel(
                "Immediate retailer fill",
                "share of units",
                [row["mean_immediate_fill"] for row in summaries.values()],
                "The belief policies filled nearly all customer units within their request week.",
            ),
            panel(
                "Peak retailer backlog",
                "items",
                [row["mean_retailer_peak_backlog"] for row in summaries.values()],
                "The largest retailer deficits by week were higher under base stock.",
            ),
        ],
        "schema": "gnn-supply-chains/pilot-v1",
        "design": {
            "seeds": SEEDS,
            "config": asdict(config),
            "config_sha256": config.digest,
            "fixture_sha256": fixture.digest,
            "model_sha256": check_model(),
            "unit_of_analysis": "one matched demand path",
        },
        "summary": summaries,
        "paired_differences": paired,
        "episodes": episodes,
        "example_seed_17": {
            "demand": example["demand"],
            "scores": {row["policy"]: row["scores"] for row in example["runs"]},
        },
    }


def main() -> None:
    evidence = build()
    output = ROOT / "evidence" / "pilot.json"
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(json_bytes(evidence))
    print(f"{len(evidence['episodes'])} matched demand paths, {len(LABELS)} policy conditions")
    for key, result in evidence["summary"].items():
        print(
            f"{key}: mean cost {result['mean_cost']:.2f}, mean fill {result['mean_immediate_fill']:.4f}"
        )


if __name__ == "__main__":
    main()
