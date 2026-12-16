"""Configuration, independent demand shocks and public information channels."""

import json
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
from random import Random

STAGES = ("retailer", "wholesaler", "distributor", "factory")
TIME_UNIT = "week"
REPORT_CHANNEL = "retailer-final-demand"
CONFIG_SCHEMA = "gnn-supply-chains/config-v1"


@dataclass(frozen=True, slots=True)
class Config:
    schema: str
    weeks: int
    delivery_delay: int
    message_delay: int
    initial_on_hand: tuple[int, ...]
    initial_outbound: tuple[int, ...]
    initial_pipeline: tuple[tuple[int, ...], ...]
    initial_orders: tuple[tuple[int, ...], ...]
    demand_low: int
    demand_high: int
    change_week: int
    demand_jitter: int
    warmup: int
    holding_rate: int
    backlog_rate: int
    report_price: int
    report_cycle: int
    order_cap: int
    cover_weeks: int
    forecast_gain: float
    high_prior: float
    regime_hazard: float
    order_likelihood_scale: float
    report_likelihood_scale: float

    @property
    def digest(self) -> str:
        return sha256(json_bytes(asdict(self))).hexdigest()

    def initial_open_orders(self, stage: int) -> int:
        return self.initial_outbound[stage] + sum(
            row[stage] for row in self.initial_pipeline + self.initial_orders
        )


def json_bytes(value: object) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def _unique(pairs: list[tuple[str, object]]) -> dict:
    value = dict(pairs)
    if len(value) != len(pairs):
        raise ValueError("Duplicate configuration key")
    return value


def _units(row: object) -> tuple[int, ...]:
    if (
        not isinstance(row, list)
        or len(row) != len(STAGES)
        or any(type(units) is not int or not 0 <= units <= 1_000_000 for units in row)
    ):
        raise ValueError("Inventory and initial order vectors require four nonnegative quantities")
    return tuple(row)


def load_config(path: Path) -> Config:
    raw = json.loads(path.read_text(), object_pairs_hook=_unique)
    if not isinstance(raw, dict) or set(raw) != set(Config.__dataclass_fields__):
        raise ValueError("Unexpected or missing configuration fields")
    if raw["schema"] != CONFIG_SCHEMA:
        raise ValueError("Unknown configuration schema")
    for name in ("initial_on_hand", "initial_outbound"):
        raw[name] = _units(raw[name])
    for name in ("initial_pipeline", "initial_orders"):
        if not isinstance(raw[name], list):
            raise ValueError(f"{name} must be a sequence of quantity vectors")
        raw[name] = tuple(_units(row) for row in raw[name])
    fractions = ("forecast_gain", "high_prior", "regime_hazard")
    scales = ("order_likelihood_scale", "report_likelihood_scale")
    excluded = (
        "schema",
        "initial_on_hand",
        "initial_outbound",
        "initial_pipeline",
        "initial_orders",
        *fractions,
        *scales,
    )
    for name in set(raw).difference(excluded):
        if type(raw[name]) is not int or not 0 <= raw[name] <= 1_000_000:
            raise ValueError(f"{name} must be a nonnegative integer no greater than 1000000")
    for name in fractions + scales:
        value = raw[name]
        if type(value) not in (int, float) or not 1e-9 <= value <= 1e9:
            raise ValueError(f"{name} must be within [1e-9, 1e9]")
        if name in fractions and value >= 1:
            raise ValueError(f"{name} must be less than one")
    config = Config(**raw)
    if not 2 <= config.weeks <= 4096 or not 2 <= config.change_week <= config.weeks:
        raise ValueError("Invalid number of weeks or demand change week")
    if not 0 <= config.warmup <= config.weeks - 2:
        raise ValueError("Warm-up must leave at least two evaluation ticks")
    if (
        not 1 <= config.delivery_delay <= config.weeks
        or not 1 <= config.message_delay <= config.weeks
    ):
        raise ValueError("Delivery and message delays must be positive")
    if len(config.initial_pipeline) != config.delivery_delay - 1 or (
        len(config.initial_orders) != config.message_delay
    ):
        raise ValueError("Initial pipeline rows must cover the declared delays")
    if not 0 <= config.demand_jitter <= config.demand_low <= config.demand_high:
        raise ValueError("Demand levels must be ordered and never generate negative demand")
    if min(config.report_cycle, config.order_cap, config.cover_weeks) < 1:
        raise ValueError("Report cycle, order cap and cover weeks must be positive")
    return config


def demand_events(config: Config, seed: int) -> tuple[int, ...]:
    """Sample immutable retailer demand before policies are run."""
    values = []
    for week in range(1, config.weeks + 1):
        level = config.demand_low if week < config.change_week else config.demand_high
        stream = Random(int.from_bytes(sha256(f"{seed}/demand/{week}".encode()).digest()))
        jitter = stream.randint(-config.demand_jitter, config.demand_jitter)
        values.append(level + jitter)
    return tuple(values)


@dataclass(frozen=True, slots=True)
class Message:
    stage: int
    quantity: int
    ordered_week: int
    due_week: int


@dataclass(frozen=True, slots=True)
class Report:
    source_week: int
    delivered_week: int
    quantity: int
    price: int
    channel: str = REPORT_CHANNEL

    def __post_init__(self) -> None:
        if (
            self.channel != REPORT_CHANNEL
            or type(self.source_week) is not int
            or type(self.delivered_week) is not int
            or not 1 <= self.source_week < self.delivered_week
            or type(self.quantity) is not int
            or self.quantity < 0
            or type(self.price) is not int
            or self.price < 0
        ):
            raise ValueError("Inadmissible demand report")


@dataclass(frozen=True, slots=True)
class View:
    week: int
    stage: int
    stock: int
    backlog: int
    orders: int
    arrivals: int
    reports: tuple[Report, ...] = ()

    def __post_init__(self) -> None:
        if (
            type(self.week) is not int
            or self.week < 1
            or type(self.stage) is not int
            or not 0 <= self.stage < len(STAGES)
            or any(
                type(q) is not int or q < 0
                for q in (self.stock, self.backlog, self.orders, self.arrivals)
            )
            or type(self.reports) is not tuple
            or any(
                type(report) is not Report or report.delivered_week != self.week
                for report in self.reports
            )
        ):
            raise ValueError("Inadmissible local view")
