"""Check the actual policy arguments, their digests and the resulting decisions."""

import unittest
from copy import deepcopy
from hashlib import sha256

from examples.trace import trace
from studies.decision_time import compare, run
from studies.primary import online as first
from studies.primary import operators as primary
from studies.primary import validation as primary_check
from studies.second import online as other
from studies.second import operators as second
from studies.second import validation as second_check
from vendor.gnn_execute.study import encode


class DecisionTimeTests(unittest.TestCase):
    def observed(self, key, world, p, arm):
        online = first if key == "primary" else other
        calls = []

        def make_policy():
            def inspect(view, settings, name):
                self.assertEqual(settings, {k: p[k] for k in online.POLICY_PARAMETERS})
                self.assertNotIn("seed", settings)
                self.assertEqual(name, arm)
                action = online.decide(view, settings, name)
                calls.append(
                    dict(
                        observation=deepcopy(view),
                        inputs=sha256(encode(view)).hexdigest(),
                        action=deepcopy(action),
                    )
                )
                # Mutating the policy's arguments cannot alter a receipt or the next call.
                view.clear()
                settings.clear()
                return action

            return inspect

        result = run(key, world, p | {"seed": 10001}, arm, policy_factory=make_policy)
        self.assertEqual(calls, result["steps"])
        return result

    def test_compatibility_with_both_generators_and_independent_scores(self):
        for key, op, check in (
            ("primary", primary, primary_check),
            ("second", second, second_check),
        ):
            for phase, patch in op.SPEC["settings"].items():
                p = op.SPEC["parameters"] | patch
                for generate in (op.generate, check.generate):
                    world = generate(10001, p)
                    for arm in (op.SPEC["baseline"], op.SPEC["proposal"]):
                        with self.subTest(key=key, phase=phase, generator=generate, arm=arm):
                            actual = self.observed(key, world, p, arm)["decision"]
                            expected = op.decide(op.observe(world, p), p, arm)
                            self.assertEqual(actual, expected)
                            score = check.score(world, actual, p)
                            for name, value in op.score(world, expected, p).items():
                                self.assertAlmostEqual(score[name], value, delta=1e-9)

    def test_development_pairs_score_both_rules_on_each_world(self):
        for key, op, check in (
            ("primary", primary, primary_check),
            ("second", second, second_check),
        ):
            seeds = [10002, 10001]
            baseline, proposal = op.SPEC["baseline"], op.SPEC["proposal"]
            p = op.SPEC["parameters"] | op.SPEC["settings"]["development"]
            report = compare(key, seeds)
            self.assertEqual(report["schema"], "gnn-decision-time-pairs/2026-12-29")
            self.assertEqual(report["phase"], "development")
            self.assertFalse(report["registered"])
            self.assertEqual(report["custom_arms"], [])
            self.assertEqual((report["baseline"], report["proposal"]), (baseline, proposal))
            self.assertEqual(report["direction"], op.SPEC["direction"])
            self.assertEqual(report["unit"], op.SPEC["unit"])
            self.assertEqual([row["seed"] for row in report["rows"]], seeds)
            gains = []
            for row in report["rows"]:
                self.assertNotIn("inputs", row)
                world = op.generate(row["seed"], p)
                for arm in (baseline, proposal):
                    result = row["arms"][arm]
                    actual = self.observed(key, world, p, arm)
                    self.assertEqual(result["steps"], actual["steps"])
                    self.assertEqual(result["decision"], actual["decision"])
                    independent = check.score(world, result["decision"], p)
                    for name in ("score", "recovery"):
                        self.assertAlmostEqual(result[name], independent[name], delta=1e-9)
                a, b = row["arms"][baseline], row["arms"][proposal]
                self.assertEqual(row["changed"], a["decision"] != b["decision"])
                gains.append(a["score"] - b["score"])  # Both studies minimize cost.
                self.assertEqual(row["gain"], gains[-1])
            self.assertEqual(report["mean_gain"], sum(gains) / len(gains))

    def test_comparison_requires_distinct_development_seeds(self):
        for seeds in ([], [10001, 10001], [60000], [9999], [10064], [10001.0]):
            with self.subTest(seeds=seeds), self.assertRaises(ValueError):
                compare("primary", seeds)

    def test_comparison_creates_new_policies_for_each_arm_and_seed(self):
        histories = []

        class Policy:
            def __init__(self):
                self.calls = []
                histories.append(self.calls)

            def __call__(self, view, settings, arm):
                self.calls.append((arm, deepcopy(view)))
                return [0, 0]

        report = compare("second", [10000, 10063], baseline_factory=Policy, proposal_factory=Policy)
        self.assertEqual(report["custom_arms"], [report["baseline"], report["proposal"]])
        expected = []
        for row in report["rows"]:
            for arm, result in row["arms"].items():
                expected.append([(arm, s["observation"]) for s in result["steps"]])
                self.assertGreater(len(result["steps"]), 1)
                self.assertTrue(all(s["action"] == [0, 0] for s in result["steps"]))
            self.assertFalse(row["changed"])
            self.assertEqual(row["gain"], 0)
        self.assertEqual(histories, expected)
        shared = Policy()
        for factory in (lambda: shared, lambda: shared.__call__):
            with self.assertRaisesRegex(ValueError, "fresh callable"):
                compare("second", [10001], baseline_factory=factory, proposal_factory=factory)
            with self.assertRaisesRegex(ValueError, "fresh callable"):
                compare("second", [10001, 10002], proposal_factory=factory)

    def test_public_trace_uses_per_decision_inputs(self):
        for key, op in (("primary", primary), ("second", second)):
            row = trace(key)
            self.assertEqual(row["schema"], "gnn-decision-time/2026-12-29")
            self.assertEqual(
                (row["sample"], row["phase"], row["seed"]), ("historical", "stress", 60000)
            )
            self.assertFalse(row["registered"])
            self.assertEqual(row["custom_arms"], [])
            self.assertNotIn("inputs", row)
            p = op.SPEC["parameters"] | op.SPEC["settings"][row["phase"]]
            world = op.generate(row["seed"], p)
            for arm in (op.SPEC["baseline"], op.SPEC["proposal"]):
                result = self.observed(key, world, p, arm)
                self.assertTrue(result["steps"])
                self.assertEqual(row["arms"][arm], result | op.score(world, result["decision"], p))

    def test_only_the_purchased_report_can_reach_the_order(self):
        p = primary.SPEC["parameters"] | dict(accuracy=1, persistence=1)
        for arm, snapshot in (("opening_report", 0), ("deadline_report", 4)):
            signals = [0] * (p["due"] + 1)
            result = self.observed("primary", dict(signals=signals), p, arm)
            purchase, order = result["steps"]
            self.assertEqual(
                purchase["observation"],
                dict(stage="purchase", earliest=0, latest=4, cutoff=5),
            )
            self.assertEqual(purchase["action"], snapshot)
            self.assertEqual(
                order["observation"],
                dict(stage="order", purchase=snapshot, cutoff=5, release=snapshot + 1, report=0),
            )
            changed = [1] * len(signals)
            changed[snapshot] = 0
            self.assertEqual(result, self.observed("primary", dict(signals=changed), p, arm))
            changed[snapshot] = 1
            after = self.observed("primary", dict(signals=changed), p, arm)["steps"]
            self.assertEqual(after[0], purchase)
            self.assertNotEqual(after[1]["inputs"], order["inputs"])
            self.assertEqual([order["action"], after[1]["action"]], [p["low"], p["high"]])

    def test_purchase_is_committed_before_reading_the_response(self):
        p = primary.SPEC["parameters"]
        calls = []

        class Reports:
            def __getitem__(self, index):
                calls.append(("access", index))
                return 0

        def policy(view, settings, arm):
            calls.append((view["stage"], view.get("latest")))
            return first.decide(view, settings, arm)

        run("primary", dict(signals=Reports()), p, "deadline_report", policy_factory=lambda: policy)
        self.assertEqual(calls, [("purchase", 4), ("access", 4), ("order", None)])

    def test_both_arms_can_choose_any_timely_snapshot(self):
        p = primary.SPEC["parameters"]
        world = {"signals": [0, 1, 0, 1, 1]}
        for snapshot in range(5):

            def policy(view, settings, arm, choice=snapshot):
                if view["stage"] == "purchase":
                    return choice
                return settings["low"]

            runs = [
                run("primary", world, p, arm, policy_factory=lambda: policy)
                for arm in ("deadline_report", "opening_report")
            ]
            self.assertEqual(*runs)
            offer, order = runs[0]["steps"]
            self.assertEqual(offer["action"], snapshot)
            self.assertEqual(order["observation"]["report"], world["signals"][snapshot])
            self.assertEqual(order["observation"]["release"], snapshot + p["report_lag"])

    def test_invalid_purchases_are_rejected_before_reading_signals(self):
        p = primary.SPEC["parameters"]
        for arm in ("opening_report", "deadline_report"):
            for invalid in (-1, 5, 0.0, True, "0"):
                with (
                    self.subTest(arm=arm, action=invalid),
                    self.assertRaisesRegex(ValueError, "snapshot"),
                ):
                    run(
                        "primary",
                        {},
                        p,
                        arm,
                        policy_factory=lambda choice=invalid: lambda *_: choice,
                    )
            with self.assertRaisesRegex(ValueError, "calendar"):
                run("primary", {}, p | {"report_lag": -1}, arm)

    def test_declined_late_and_impossible_orders_need_no_signals(self):
        base = primary.SPEC["parameters"]
        for arm in ("opening_report", "deadline_report"):
            for patch in (dict(report_fee=100), dict(lead=6, report_lag=2), dict(lead=8)):
                p = base | patch
                result = self.observed("primary", {}, p, arm)
                self.assertIsNone(result["decision"]["purchase"])
                for step in result["steps"]:
                    self.assertNotIn("report", step["observation"])
                if p["lead"] > p["due"]:
                    self.assertEqual(result["steps"], [])
                    self.assertEqual(result["decision"]["quantity"], 0)

    def test_only_opening_inventory_reaches_the_stocking_policy(self):
        p = second.SPEC["parameters"] | dict(days=2)
        low, high = [2, 2, False], [5, 5, True]
        for arm in ("separate_stock", "substitution_stock"):
            world = dict(demand=[low, low])
            result = self.observed("second", world, p, arm)
            opening, tomorrow = result["steps"]
            self.assertEqual(opening["observation"], dict(day=0, inventory=[0, 0]))
            self.assertEqual(set(tomorrow["observation"]), {"day", "inventory"})
            changed = self.observed("second", dict(demand=[high, low]), p, arm)["steps"]
            self.assertEqual(opening, changed[0])
            self.assertNotEqual(tomorrow["inputs"], changed[1]["inputs"])
            self.assertNotEqual(tomorrow["action"], changed[1]["action"])
            # Final closing demand can affect the score but never a policy input.
            late = dict(demand=[low, high])
            self.assertEqual(result, self.observed("second", late, p, arm))
            self.assertNotEqual(
                second.score(world, result["decision"], p),
                second.score(late, result["decision"], p),
            )

    def test_stock_orders_require_an_ordered_pair(self):
        p = second.SPEC["parameters"] | dict(days=2)
        world = dict(demand=[[2, 2, False], [5, 5, True]])
        for invalid in ({0: 3, 1: 2}, {0, 1}, None, (False, 2), [-1, 1], (1,)):
            with self.subTest(action=invalid), self.assertRaisesRegex(
                ValueError, "invalid stock order"
            ):
                run("second", world, p, "separate_stock", policy_factory=lambda: lambda *_: invalid)
        result = run("second", world, p, "separate_stock", policy_factory=lambda: lambda *_: (3, 2))
        self.assertEqual(result["decision"]["orders"], [[3, 2], [3, 2]])
        self.assertEqual(result["steps"][1]["observation"]["inventory"], [1, 0])

    def test_custom_decline_and_stock_order_are_binding(self):
        def decline(view, settings, arm):
            return None if view["stage"] == "purchase" else settings["low"]

        p = primary.SPEC["parameters"]
        result = run("primary", {}, p, "deadline_report", policy_factory=lambda: decline)
        self.assertEqual(result["decision"], dict(purchase=None, order_time=5, quantity=p["low"]))
        self.assertNotIn("report", result["steps"][1]["observation"])

        p = second.SPEC["parameters"] | dict(days=2)
        world = dict(demand=[[2, 2, False], [5, 5, True]])
        result = run("second", world, p, "separate_stock", policy_factory=lambda: lambda *_: [3, 2])
        self.assertEqual(result["steps"][1]["observation"]["inventory"], [1, 0])
        self.assertEqual(result["decision"]["orders"], [[3, 2], [3, 2]])
