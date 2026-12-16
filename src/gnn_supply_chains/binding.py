"""Offline source binding for the procedural GNN experiment."""

import json
import re
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path

from .orders import STAGES, TIME_UNIT, Config, Message, Report, View, demand_events, load_config
from .pipeline import Shipment, fulfill, weekly_clock
from .policies import Controller, Decision, Policy
from .simulation import score

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "fixtures" / "small.json"
MODEL = ROOT / "models" / "four-stage.gnn.md"


def name(symbol: object) -> str:
    if hasattr(symbol, "__qualname__"):
        return symbol.__qualname__
    return f"{symbol.__objclass__.__name__}.{symbol.__name__}"


def check_model(path: Path = MODEL) -> str:
    raw = path.read_bytes()
    parsed = re.split(r"^## (.+)$", raw.decode(), flags=re.MULTILINE)
    sections = parsed[1::2]
    if len(set(sections)) != len(sections):
        raise ValueError("Duplicate GNN section")
    actual = {
        title: body.strip().splitlines() for title, body in zip(sections, parsed[2::2], strict=True)
    }
    config = load_config(FIXTURE)
    weeks, stages, policies = config.weeks, len(STAGES), len(Policy)
    one = (weeks,)
    chain = (policies, weeks, stages)
    factors = {
        "demand": (demand_events, one, "int"),
        "orders": (Message.quantity, chain, "int"),
        "shipment": (Shipment.quantity, chain, "int"),
        "stock": (View.stock, chain, "int"),
        "arrivals": (View.arrivals, chain, "int"),
        "backlog": (View.backlog, chain, "int"),
        "fulfillment": (fulfill, chain, "int"),
        "report": (Report.quantity, chain, "int"),
        "beliefHigh": (Decision.high_probability, chain, "float"),
        "ordered": (Decision.quantity, chain, "int"),
        "query": (Decision.request_report, chain, "int"),
        "cost": (score, (policies,), "int"),
    }
    required = {
        "StateSpaceBlock": [
            f"{key}[{','.join(map(str, shape))},type={dtype}]"
            for key, (_, shape, dtype) in factors.items()
        ],
        "FactorBindings": [f"{key}={name(data[0])}" for key, data in factors.items()],
        "AxisBindings": [
            f"week={weeks}:{name(weekly_clock)}",
            f"stage={stages}:STAGES",
            f"policy={policies}:{name(Policy)}",
            "regime=2:Config.demand_low,Config.demand_high",
        ],
        "PriorBindings": [
            f"high_prior={name(Config.high_prior)}",
            f"initial_on_hand={name(Config.initial_on_hand)}",
            f"initial_open_orders={name(Config.initial_open_orders)}",
            f"controller={name(Controller.initialize)}",
        ],
        "ActionSpace": ["quantity=Decision.quantity", "report=Decision.request_report", *Policy],
        "Time": ["DiscreteTime", f"ModelTimeHorizon={weeks}", f"TimeUnit={TIME_UNIT}"],
        "Connections": [
            "demand>orders",
            "ordered>orders",
            "orders>backlog",
            "arrivals>stock",
            "stock>fulfillment",
            "backlog>fulfillment",
            "fulfillment>shipment",
            "shipment>arrivals",
            "demand>report",
            "query>report",
            "report>beliefHigh",
            "orders>beliefHigh",
            "beliefHigh>ordered",
            "stock>ordered",
            "backlog>ordered",
            "stock>cost",
            "backlog>cost",
            "query>cost",
        ],
    }
    for section, value in required.items():
        if actual.get(section) != value:
            raise ValueError(f"Model drift in {section}")
    fields = [line.split("=", 1) for line in actual["InitialParameterization"]]
    expected = asdict(config)
    expected.pop("schema")
    parameters = {key: json.loads(value) for key, value in fields}
    if len(parameters) != len(fields) or parameters != json.loads(json.dumps(expected)):
        raise ValueError("Model drift in InitialParameterization")
    return sha256(raw).hexdigest()
