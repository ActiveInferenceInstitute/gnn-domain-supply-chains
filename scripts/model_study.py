"""Rerun the belief controller on common demand paths at alternative purchase intervals."""

import json
import sys
from dataclasses import replace
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.gnn_supply_chains.binding import FIXTURE, load_config  # noqa: E402
from src.gnn_supply_chains.orders import demand_events  # noqa: E402
from src.gnn_supply_chains.pipeline import replay  # noqa: E402
from src.gnn_supply_chains.policies import Policy  # noqa: E402
from src.gnn_supply_chains.simulation import score  # noqa: E402

CYCLES = (1, 2, 3, 4, 6, 8, 12)


def compare(config, seed, cycle):
    if type(cycle) is not int or cycle < 1:
        raise ValueError("expected a positive integer report interval")
    config = replace(config, report_cycle=cycle)
    demand = demand_events(config, seed)

    def evaluate(enabled):
        public, private = replay(config, demand, Policy.BELIEF, enabled)
        scores = score(config, demand, public, private)
        operating = scores["costs"]["holding"] + scores["costs"]["backlog"]
        reports = sum(desk["decision"]["request_report"]
                      for frame in public["frames"][config.warmup:] for desk in frame["desks"])
        if operating + config.report_price * reports != scores["total_cost"]:
            raise ValueError("purchase ledger failed to reconcile")
        return {"reports": reports, "total": scores["total_cost"], "operating": operating,
                "immediate": scores["immediate_customer_units"]}

    return {"seed": seed, "cycle": cycle, "paid": evaluate(True), "masked": evaluate(False),
            "requested": sum(demand[config.warmup:])}


def study():
    config = replace(load_config(FIXTURE), demand_jitter=1)
    paths = []
    summaries = []
    for cycle in CYCLES:
        sample = [compare(config, seed, cycle) for seed in range(10)]
        paths.extend(sample)
        differences = {k: [x["paid"][k] - x["masked"][k] for x in sample]
                       for k in ("total", "operating", "immediate")}
        summaries.append({"interval_weeks": cycle, "scored_reports": sample[0]["paid"]["reports"],
                          "mean_extra_cost": mean(differences["total"]),
                          "mean_extra_operating_cost": mean(differences["operating"]),
                          "mean_operating_saving": -mean(differences["operating"]),
                          "extra_immediate_units": sum(differences["immediate"]),
                          "cheaper_paths": sum(x < 0 for x in differences["total"])})
    calendar = []
    for week in range(config.change_week, config.change_week + 4):
        for cycle in (3, 4):
            sample = [compare(replace(config, change_week=week), seed, cycle) for seed in range(10)]
            calendar.append({"week": week, "cycle": cycle,
                             "mean_extra_cost": mean(x["paid"]["total"] - x["masked"]["total"]
                                                     for x in sample),
                             "extra_units": sum(x["paid"]["immediate"] - x["masked"]["immediate"]
                                                for x in sample), "paths": sample})
    wins = sum(x["mean_extra_cost"] < 0 for x in summaries)
    return {
        "question": "Can a different fixed purchase interval reduce the cost of using retailer reports?",
        "finding": (f"Of {len(CYCLES)} schedules, {wins} beat the no-purchase policy on mean total cost. "
                    "All schedules were simulated again with demand and price held fixed."),
        "limitation": "The step date also changes time in the high-demand regime. Each pair shares a demand path.",
        "report_price": config.report_price, "paths": paths, "summary": summaries, "calendar": calendar,
    }


def recompute() -> bytes:
    return (json.dumps(study(), indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    (ROOT / "evidence/model-study.json").write_bytes(recompute())
