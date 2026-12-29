"""Independent conservation, score and observation-boundary checks."""

import json
import subprocess
import sys
import tempfile
import unittest
from collections import defaultdict
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

from experiment import replay_prefix
from src.gnn_supply_chains.binding import FIXTURE, MODEL, ROOT, check_model
from src.gnn_supply_chains.orders import Report, View, demand_events, json_bytes, load_config
from src.gnn_supply_chains.pipeline import replay
from src.gnn_supply_chains.policies import Controller, Parameters, Policy
from src.gnn_supply_chains.simulation import run, score


def independent_variance(values: list[int]) -> float:
    count = len(values)
    return (count * sum(v * v for v in values) - sum(values) ** 2) / count**2


def independently_score(warmup: int, demand: list[int], output: dict, state: dict) -> dict:
    weeks = output["frames"][warmup:]
    variance = independent_variance(demand[warmup:])
    throughput = 0
    components = dict.fromkeys(("holding", "backlog", "reporting"), 0)
    by_desk = [[] for _ in range(4)]
    unserved_by_week: dict[int, int] = {}
    for t, request in enumerate(demand, 1):
        unserved_by_week[t] = request
        customer_lots = [row for row in state["ledger"][t - 1]["fulfillment"] if row["stage"] == 0]
        for lot in customer_lots:
            first = next(k for k, quantity in unserved_by_week.items() if quantity > 0)
            if first != lot["requested_week"]:
                raise ValueError("Retailer fulfillment skipped an earlier request")
            unserved_by_week[first] -= lot["quantity"]
            if unserved_by_week[first] < 0:
                raise ValueError("Retailer fulfilled a request twice")
            if t == first and t > warmup:
                throughput += lot["quantity"]
    for frame in weeks:
        for stage, desk in enumerate(frame["desks"]):
            by_desk[stage].append(desk["decision"]["quantity"])
            for label, cost in desk["costs"].items():
                components[label] += cost
    return {
        "costs": components,
        "total_cost": sum(components.values()),
        "variance_ratio": [
            independent_variance(quantities) / variance if variance else None
            for quantities in by_desk
        ],
        "immediate_customer_units": throughput,
        "immediate_fill_rate": throughput / sum(demand[warmup:]) if sum(demand[warmup:]) else None,
    }


class DomainTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = load_config(FIXTURE)

    def test_hand_computed_fifo_microcase(self) -> None:
        empty = (0, 0, 0, 0)
        config = replace(
            self.config,
            weeks=6,
            change_week=5,
            warmup=0,
            initial_on_hand=(2, 2, 2, 2),
            initial_outbound=empty,
            initial_pipeline=(empty,),
            initial_orders=(empty,),
            demand_low=2,
            demand_high=2,
            cover_weeks=1,
        )
        demand = (2, 2, 0, 0, 0, 0)
        public, truth = replay(config, demand, Policy.BASE_STOCK, False)
        retailer = [week["desks"][0] for week in public["frames"]]
        self.assertEqual([row["view"]["arrivals"] for row in retailer[:4]], [0, 0, 0, 2])
        self.assertEqual([row["view"]["backlog"] for row in retailer[:4]], [0, 2, 2, 0])
        self.assertEqual([row["customer_deliveries"] for row in truth["ledger"][:4]], [2, 0, 0, 2])
        self.assertEqual(truth["ledger"][3]["fulfillment"][0]["requested_week"], 2)
        self.assertEqual(score(config, demand, public, truth)["immediate_fill_rate"], 0.5)

    def test_prefix_rejects_invalid_delays(self) -> None:
        demand = (0,) * self.config.weeks
        for field in ("message_delay", "delivery_delay"):
            for delay in (0, -1, True, 1.0):
                with self.subTest(field=field, delay=delay):
                    config = replace(self.config, **{field: delay})
                    with self.assertRaisesRegex(ValueError, "Delivery and message delays"):
                        replay_prefix(config, demand, Policy.BASE_STOCK, False)

    def test_prefix_rejects_invalid_horizons_and_queues(self) -> None:
        for weeks in (0, True, 1.0):
            with self.subTest(weeks=weeks), self.assertRaisesRegex(ValueError, "Replay weeks"):
                config = replace(self.config, weeks=weeks)
                replay_prefix(config, (0,) * int(weeks), Policy.BELIEF, True)
        empty = (0, 0, 0, 0)
        for config in (
            replace(self.config, initial_pipeline=()),
            replace(self.config, initial_orders=(empty, (100, 0, 0, 0))),
        ):
            with self.subTest(config=config), self.assertRaisesRegex(ValueError, "rows"):
                replay_prefix(config, (0,) * config.weeks, Policy.BASE_STOCK, False)

    def test_one_week_replay_keeps_delayed_shipments_pending(self) -> None:
        empty = (0, 0, 0, 0)
        config = replace(
            self.config,
            weeks=1,
            delivery_delay=2,
            message_delay=2,
            initial_pipeline=(empty,),
            initial_outbound=(3, 0, 0, 0),
            initial_orders=((0, 0, 0, 2), empty),
        )
        public, truth = replay_prefix(config, (2,), Policy.BASE_STOCK, False)
        full, full_truth = replay(replace(config, weeks=3), (2, 99, 0), Policy.BASE_STOCK, False)
        self.assertEqual(public["frames"], full["frames"][:1])
        self.assertEqual(truth["ledger"], full_truth["ledger"][:1])

        self.assertEqual([frame["week"] for frame in public["frames"]], [1])
        self.assertEqual(truth["ledger"][0]["in_transit"], 5)
        self.assertCountEqual(
            [
                (shipment["stage"], shipment["quantity"], shipment["due_week"])
                for shipment in truth["shipments"]
                if shipment["due_week"] > config.weeks
            ],
            [(0, 3, 2), (3, 2, 3)],
        )

    def test_independent_goods_and_delays(self) -> None:
        public, evaluator = run(self.config, 17)
        for mode, checked in zip(public["runs"], evaluator["runs"], strict=True):
            receipts: dict[tuple[int, int], int] = defaultdict(int)
            incoming: dict[tuple[int, int], int] = defaultdict(int)
            produced: dict[int, int] = defaultdict(int)
            for shipment in checked["shipments"]:
                due, dispatch = shipment["due_week"], shipment["dispatched_week"]
                self.assertEqual(due, dispatch + 2)
                self.assertGreater(shipment["quantity"], 0)
                receipts[due, shipment["stage"]] += shipment["quantity"]
            for message in checked["orders"]:
                self.assertEqual(message["due_week"], message["ordered_week"] + 1)
                if message["stage"] == 3:
                    produced[message["due_week"]] += message["quantity"]
                else:
                    incoming[message["due_week"], message["stage"] + 1] += message["quantity"]
            initial = sum(self.config.initial_on_hand) + sum(
                shipment["quantity"]
                for shipment in checked["shipments"]
                if shipment["dispatched_week"] <= 0
            )
            self.assertEqual(initial, 80)
            self.assertEqual(initial, checked["initial_goods"])
            net = initial
            for week in checked["ledger"]:
                t = week["week"]
                net += produced[t] - week["customer_deliveries"]
                self.assertEqual(week["production"], produced[t])
                stock = week["on_hand"]
                in_transit = sum(
                    record["quantity"]
                    for record in checked["shipments"]
                    if record["dispatched_week"] <= t < record["due_week"]
                )
                self.assertEqual(week["in_transit"], in_transit)
                self.assertEqual(sum(stock) + in_transit, net)
                for stage, row in enumerate(mode["frames"][t - 1]["desks"]):
                    self.assertGreaterEqual(stock[stage], 0)
                    self.assertGreaterEqual(row["view"]["backlog"], 0)
                    self.assertLessEqual(row["decision"]["quantity"], self.config.order_cap)
                    self.assertEqual(row["view"]["arrivals"], receipts[t, stage])
                    self.assertEqual(
                        row["view"]["orders"],
                        incoming[t, stage] if stage else evaluator["demand"][t - 1],
                    )

    def test_flat_demand_yields_undefined_ratios(self) -> None:
        config = replace(self.config, demand_high=4)
        _, truth = run(config, 17)
        for mode in truth["runs"]:
            self.assertEqual(mode["scores"]["variance_ratio"], [None] * 4)

    def test_reports_are_paid_delayed_and_removable(self) -> None:
        public, evaluator = run(self.config, 17, True)
        blocked, blocked_truth = run(self.config, 17, False)
        self.assertEqual(evaluator["demand"], blocked_truth["demand"])
        self.assertEqual(public["runs"][:2], blocked["runs"][:2])
        belief = public["runs"][2]["frames"]
        reports = evaluator["runs"][2]["reports"]
        self.assertTrue(reports)
        for item in reports:
            t, receiver = item["source_week"], item["stage"]
            sent = belief[t - 1]["desks"][receiver]
            delivered = belief[t]["desks"][receiver]
            self.assertTrue(sent["decision"]["request_report"])
            self.assertEqual(sent["costs"]["reporting"], item["price"])
            self.assertEqual(
                delivered["view"]["reports"], ({k: v for k, v in item.items() if k != "stage"},)
            )
            self.assertEqual(item["quantity"], evaluator["demand"][t - 1])
        for mode in blocked["runs"]:
            for week in mode["frames"]:
                for view in week["desks"]:
                    self.assertFalse(view["view"]["reports"])
                    self.assertFalse(view["decision"]["request_report"])
                    self.assertEqual(view["costs"]["reporting"], 0)

    def test_hidden_input_counterexample(self) -> None:
        settings = Parameters.from_config(self.config)
        control = Controller.initialize(Policy.BELIEF, 1, self.config)

        class EvaluatorFields:
            @property
            def demand(self) -> int:
                raise AssertionError("Access to hidden demand")

        injected = {
            "week": 1,
            "stage": 1,
            "stock": 12,
            "backlog": 0,
            "orders": 4,
            "arrivals": 4,
            "demand": EvaluatorFields(),
        }
        with self.assertRaises(TypeError):
            View(**injected)
        with self.assertRaisesRegex(ValueError, "ordered local View"):
            control.choose(injected, settings, True)
        with self.assertRaisesRegex(ValueError, "Inadmissible local view"):
            View(4, 1, 12, 0, 4, 4, (Report(4, 5, 8, 2),))
        with self.assertRaisesRegex(ValueError, "Inadmissible local view"):
            View(1, 1, -1, 0, 4, 4)

    def test_allowed_observation_updates_order_and_belief(self) -> None:
        settings = Parameters.from_config(self.config)
        first = Controller.initialize(Policy.BELIEF, 1, self.config)
        second = Controller.initialize(Policy.BELIEF, 1, self.config)
        view = View(1, 1, 12, 0, 4, 4)
        low = first.choose(view, settings, True)
        high = second.choose(replace(view, orders=8), settings, True)
        self.assertGreater(high.high_probability, low.high_probability)
        self.assertGreater(high.quantity, low.quantity)

    def test_future_demand_keeps_past_actions(self) -> None:
        demand = demand_events(self.config, 17)
        changed = demand[:8] + (30,) * (len(demand) - 8)
        for mode in Policy:
            same, _ = replay(self.config, demand, mode, True)
            altered, _ = replay(self.config, changed, mode, True)
            self.assertEqual(same["frames"][:8], altered["frames"][:8])

    def test_binding_rejects_prior_drift(self) -> None:
        self.assertEqual(check_model(), sha256(MODEL.read_bytes()).hexdigest())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "model.gnn.md"
            path.write_text(MODEL.read_text().replace("high_prior=0.1", "high_prior=0.2"))
            with self.assertRaisesRegex(ValueError, "InitialParameterization"):
                check_model(path)

    def test_cli_determinism_and_independent_readback(self) -> None:
        pairs = []
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("first", "second"):
                path = Path(tmp) / f"{name}.json"
                subprocess.run(
                    [
                        sys.executable,
                        "experiment.py",
                        "--config",
                        str(FIXTURE),
                        "--seed",
                        "17",
                        "--output",
                        str(path),
                    ],
                    cwd=ROOT,
                    check=True,
                    capture_output=True,
                )
                public = json.loads(path.read_bytes())
                evaluator = json.loads(path.with_suffix(".evaluator.json").read_bytes())
                self.assertEqual(public.pop("execution"), evaluator.pop("execution"))
                self.assertEqual(evaluator["public_sha256"], sha256(json_bytes(public)).hexdigest())
                pairs.append((public, evaluator))
        self.assertEqual(json_bytes(pairs[0]), json_bytes(pairs[1]))
        public, evaluator = pairs[0]
        self.assertEqual(evaluator["demand"], [4] * 8 + [8] * 44)
        for public_run, truth_run in zip(public["runs"], evaluator["runs"], strict=True):
            self.assertEqual(
                set(public_run["frames"][0]["desks"][0]["view"]),
                {"week", "stage", "stock", "backlog", "orders", "arrivals", "reports"},
            )
            expected = independently_score(
                self.config.warmup, evaluator["demand"], public_run, truth_run
            )
            for key, value in expected.items():
                self.assertEqual(value, truth_run["scores"][key])
