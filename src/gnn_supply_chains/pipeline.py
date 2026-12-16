"""Conserved goods flow, FIFO fulfillment and delayed order/report delivery."""

from collections import defaultdict, deque
from dataclasses import asdict, dataclass

from .orders import STAGES, Config, Message, Report, View
from .policies import Controller, Parameters, Policy

EXTERNAL = len(STAGES)


@dataclass(frozen=True, slots=True)
class Shipment:
    stage: int
    quantity: int
    dispatched_week: int
    due_week: int


@dataclass(frozen=True, slots=True)
class Fulfillment:
    stage: int
    quantity: int
    requested_week: int
    fulfilled_week: int


def weekly_clock(config: Config) -> range:
    return range(1, config.weeks + 1)


def fulfill(
    stage: int, stock: int, queue: deque[tuple[int, int]], week: int
) -> tuple[int, list[Fulfillment]]:
    lots = []
    while stock and queue:
        request_week, requested = queue.popleft()
        quantity = min(stock, requested)
        lots.append(Fulfillment(stage, quantity, request_week, week))
        stock -= quantity
        if requested > quantity:
            queue.appendleft((request_week, requested - quantity))
    return stock, lots


def replay(
    config: Config, demand: tuple[int, ...], mode: Policy, shared_reports: bool,
    *, report_weeks: frozenset[int] | None = None,
) -> tuple[dict, dict]:
    if len(demand) != config.weeks or any(type(q) is not int or q < 0 for q in demand):
        raise ValueError("Playback requires one nonnegative customer request per week")
    if report_weeks is not None and any(
        type(week) is not int or not 1 <= week <= config.weeks - config.message_delay
        for week in report_weeks
    ):
        raise ValueError("Report weeks must allow delivery within the replay horizon")
    settings = Parameters.from_config(config)
    controllers = [Controller.initialize(mode, stage, config) for stage in range(len(STAGES))]
    stock = list(config.initial_on_hand)
    backlog: list[deque[tuple[int, int]]] = [deque() for _ in STAGES]
    shipments: dict[int, list[Shipment]] = defaultdict(list)
    orders: dict[int, list[Message]] = defaultdict(list)
    reports: dict[int, list[tuple[int, Report]]] = defaultdict(list)
    for due_week, row in enumerate(config.initial_pipeline + (config.initial_outbound,), 1):
        shipments[due_week].extend(
            Shipment(stage, quantity, due_week - config.delivery_delay, due_week)
            for stage, quantity in enumerate(row)
            if quantity
        )
    for due_week, row in enumerate(config.initial_orders, 1):
        orders[due_week].extend(
            Message(stage, quantity, due_week - config.message_delay, due_week)
            for stage, quantity in enumerate(row)
            if quantity
        )
    frames = []
    ledger = []
    transit = sum(shipment.quantity for batch in shipments.values() for shipment in batch)
    required_goods = sum(stock) + transit
    cumulative_production = cumulative_sales = 0

    for week in weekly_clock(config):
        arrivals = [0] * len(STAGES)
        for shipment in shipments.get(week, ()):
            arrivals[shipment.stage] += shipment.quantity
        transit -= sum(arrivals)
        stock = [amount + received for amount, received in zip(stock, arrivals, strict=True)]
        current_orders = [demand[week - 1], 0, 0, 0]
        produced = 0
        for message in orders.get(week, ()):
            supplier = message.stage + 1
            if supplier == EXTERNAL:
                produced += message.quantity
            else:
                current_orders[supplier] += message.quantity
        delivery_week = week + config.delivery_delay
        dispatched = shipments[delivery_week]
        if produced:
            dispatched.append(Shipment(EXTERNAL - 1, produced, week, delivery_week))

        fulfillment = []
        for stage, incoming in enumerate(current_orders):
            if incoming:
                backlog[stage].append((week, incoming))
            stock[stage], lots = fulfill(stage, stock[stage], backlog[stage], week)
            fulfillment.extend(lots)
            if stage:
                dispatched.extend(
                    Shipment(stage - 1, lot.quantity, week, delivery_week) for lot in lots
                )
        outstanding_requests = [sum(quantity for _, quantity in queue) for queue in backlog]
        sold = sum(lot.quantity for lot in fulfillment if lot.stage == 0)
        cumulative_production += produced
        cumulative_sales += sold
        transit += sum(shipment.quantity for shipment in dispatched)
        if sum(stock) + transit != required_goods + cumulative_production - cumulative_sales:
            raise RuntimeError("Physical goods were not conserved")

        message_week = week + config.message_delay
        can_buy = shared_reports and message_week <= config.weeks
        weekly_frames = []
        for stage, controller in enumerate(controllers):
            view = View(
                week,
                stage,
                stock[stage],
                outstanding_requests[stage],
                current_orders[stage],
                arrivals[stage],
                tuple(report for receiver, report in reports.get(week, ()) if receiver == stage),
            )
            report_due = None if report_weeks is None else week in report_weeks
            decision = controller.choose(view, settings, can_buy, report_due=report_due)
            if decision.quantity:
                orders[message_week].append(Message(stage, decision.quantity, week, message_week))
            if decision.request_report:
                reports[message_week].append(
                    (
                        stage,
                        Report(week, message_week, demand[week - 1], config.report_price),
                    )
                )
            weekly_frames.append(
                {
                    "view": asdict(view),
                    "decision": asdict(decision),
                    "costs": {
                        "holding": view.stock * config.holding_rate,
                        "backlog": view.backlog * config.backlog_rate,
                        "reporting": config.report_price if decision.request_report else 0,
                    },
                }
            )
        frames.append({"week": week, "desks": weekly_frames})
        ledger.append(
            {
                "week": week,
                "on_hand": list(stock),
                "backlog": outstanding_requests,
                "in_transit": transit,
                "production": produced,
                "customer_deliveries": sold,
                "fulfillment": [asdict(lot) for lot in fulfillment],
            }
        )

    return (
        {
            "policy": mode,
            "frames": frames,
            "outcome": {
                "status": "completed",
                "weeks": config.weeks,
                "final_on_hand": stock,
                "final_backlog": ledger[-1]["backlog"],
            },
        },
        {
            "policy": mode,
            "initial_goods": required_goods,
            "ledger": ledger,
            "shipments": [asdict(s) for batch in shipments.values() for s in batch],
            "orders": [asdict(order) for batch in orders.values() for order in batch],
            "reports": [
                {"stage": stage, **asdict(report)}
                for batch in reports.values()
                for stage, report in batch
            ],
        },
    )
