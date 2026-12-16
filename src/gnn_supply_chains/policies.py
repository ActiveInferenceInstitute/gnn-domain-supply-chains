"""Inventory targets based on local history and explicitly purchased reports."""

from dataclasses import dataclass
from enum import StrEnum
from math import exp, log

from .orders import Config, View


class Policy(StrEnum):
    BASE_STOCK = "base_stock"
    FORECAST = "forecast"
    BELIEF = "belief"


@dataclass(frozen=True, slots=True)
class Parameters:
    demand_low: int
    demand_high: int
    cover_weeks: int
    order_cap: int
    report_cycle: int
    forecast_gain: float
    high_prior: float
    regime_hazard: float
    order_likelihood_scale: float
    report_likelihood_scale: float

    @classmethod
    def from_config(cls, config: Config) -> "Parameters":
        return cls(**{name: getattr(config, name) for name in cls.__dataclass_fields__})


@dataclass(frozen=True, slots=True)
class Decision:
    quantity: int
    request_report: bool
    expected_demand: float
    high_probability: float | None


@dataclass(slots=True)
class Controller:
    mode: Policy
    stage: int
    outstanding: int
    forecast: float
    high_probability: float
    week: int = 0

    @classmethod
    def initialize(cls, mode: Policy, stage: int, config: Config) -> "Controller":
        return cls(
            mode, stage, config.initial_open_orders(stage), config.demand_low, config.high_prior
        )

    def choose(
        self, view: View, settings: Parameters, reports_enabled: bool, *, report_due: bool | None = None
    ) -> Decision:
        if type(view) is not View or view.stage != self.stage or view.week != self.week + 1:
            raise ValueError("An ordered local View is required for this stage")
        self.week = view.week
        self.outstanding -= view.arrivals
        if self.outstanding < 0:
            raise ValueError("Receipts exceeded the locally issued and initialized orders")
        estimate = settings.demand_low
        role = None
        if self.mode == Policy.FORECAST:
            self.forecast += settings.forecast_gain * (view.orders - self.forecast)
            estimate = self.forecast
        elif self.mode == Policy.BELIEF:
            prior = (1 - settings.regime_hazard) * self.high_probability
            prior += settings.regime_hazard / 2
            log_odds = log(prior) - log(1 - prior)
            log_odds += evidence(view.orders, settings, settings.order_likelihood_scale)
            for report in view.reports:
                log_odds += evidence(report.quantity, settings, settings.report_likelihood_scale)
            self.high_probability = 1 / (1 + exp(-max(-30, min(30, log_odds))))
            role = self.high_probability
            estimate = settings.demand_low + role * (settings.demand_high - settings.demand_low)
        position = view.stock + self.outstanding - view.backlog
        quantity = min(
            settings.order_cap, max(0, round(settings.cover_weeks * estimate) - position)
        )
        buy = (
            reports_enabled
            and self.stage > 0
            and self.mode == Policy.BELIEF
            and (view.week % settings.report_cycle == 0 if report_due is None else report_due)
        )
        self.outstanding += quantity
        return Decision(quantity, buy, estimate, role)


def evidence(observed: int, settings: Parameters, scale: float) -> float:
    """Return the two Laplace log likelihoods' difference."""
    return (abs(observed - settings.demand_low) - abs(observed - settings.demand_high)) / scale
