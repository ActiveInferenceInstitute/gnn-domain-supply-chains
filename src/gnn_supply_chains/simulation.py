"""Package public policy views and independent evaluator state."""

from statistics import pvariance

from .orders import STAGES, TIME_UNIT, Config, demand_events
from .pipeline import replay
from .policies import Policy

PUBLIC = "gnn-supply-chains/public-v1"
EVALUATOR = "gnn-supply-chains/evaluator-v1"


def score(config: Config, demand: tuple[int, ...], public: dict, truth: dict) -> dict:
    start = config.warmup
    frames = public["frames"][start:]
    ledger = truth["ledger"][start:]
    variance = pvariance(demand[start:])
    requested = sum(demand[start:])
    immediate = sum(
        lot["quantity"]
        for row in ledger
        for lot in row["fulfillment"]
        if lot["stage"] == 0 and lot["requested_week"] == lot["fulfilled_week"]
    )
    costs = {
        name: sum(desk["costs"][name] for frame in frames for desk in frame["desks"])
        for name in ("holding", "backlog", "reporting")
    }
    order_variances = [
        pvariance(frame["desks"][stage]["decision"]["quantity"] for frame in frames)
        for stage in range(len(STAGES))
    ]
    return {
        "warmup_weeks": start,
        "evaluation_weeks": len(frames),
        "costs": costs,
        "total_cost": sum(costs.values()),
        "customer_requested_units": requested,
        "immediate_customer_units": immediate,
        "immediate_fill_rate": immediate / requested if requested else None,
        "variance_ratio": [value / variance if variance else None for value in order_variances],
        "demand_variance": variance,
        "order_variance": order_variances,
    }


def run(config: Config, seed: int, shared_reports: bool = True) -> tuple[dict, dict]:
    demand = demand_events(config, seed)
    common = {
        "seed": seed,
        "config_sha256": config.digest,
        "time_unit": TIME_UNIT,
        "quantity_unit": "item",
        "cost_unit": "simulation credits",
        "stages": STAGES,
        "shared_reports": shared_reports,
    }
    public = {"schema": PUBLIC, **common, "runs": []}
    evaluator = {"schema": EVALUATOR, **common, "demand": demand, "runs": []}
    for mode in Policy:
        decisions, truth = replay(config, demand, mode, shared_reports)
        public["runs"].append(decisions)
        evaluator["runs"].append(truth | {"scores": score(config, demand, decisions, truth)})
    return public, evaluator
