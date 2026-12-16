import unittest

from scripts import generative as study


class SupplyStudyTests(unittest.TestCase):
    def test_receipt_is_internal_transfer(self):
        for received in range(8):
            self.assertEqual(study.position(8 + received, 7 - received, 3), 12)

    def test_late_measurement_updates_at_old_time(self):
        self.assertAlmostEqual(study.microcase()["lagged_high"], 0.65)
        self.assertAlmostEqual(study.lag_update(0.5, (0.25, 0.75), 2, 0.2, 0.8), 0.59)

    def test_orders_change_forecast_without_becoming_report_likelihood(self):
        _, prior_stamp, prediction = study.advance_filter(0.2, 4, None, 5, 0.2, 0.8)
        self.assertEqual(prior_stamp, 4)
        self.assertAlmostEqual(prediction, 0.32)
        self.assertNotEqual(study.order_quantity("ewma", 1, 2, prediction, 6),
                            study.order_quantity("ewma", 1, 5, prediction, 6))

    def test_filters_use_only_released_reports(self):
        trace = study.world(50005, study.SPEC["heldout"])["public"]
        for policy, rows in trace.items():
            for row in rows:
                for desk, report in row["reports"]:
                    self.assertEqual(report["available_at"], row["t"])
                    self.assertEqual(report["generated_at"], row["t"] - 3)
                    self.assertIn(desk, rows[row["t"] - 1]["purchases"])
                self.assertNotIn("demand", row)
                self.assertNotIn("regime", row)
            if policy in {"base_stock", "ewma"}:
                self.assertTrue(all(not row["purchases"] for row in rows))

    def test_conservation_and_capacity_on_matched_world(self):
        result = study.world(50004, study.SPEC["heldout"])
        demand = sum(result["truth"]["demand"])
        for rule, outcome in result["truth"]["outcomes"].items():
            self.assertEqual(outcome["physical_balance"] + outcome["served_eventually"],
                             48 + outcome["produced"])
            self.assertEqual(outcome["served_eventually"] + outcome["final_backlog"], demand)
            self.assertLessEqual(outcome["served_immediately"], outcome["served_eventually"])
            self.assertTrue(all(0 <= q <= 10 for row in result["public"][rule]
                                for q in row["orders"]))

    def test_equal_purchase_ceilings(self):
        self.assertEqual(sum(study.buy_report("periodic", t, 0, 0.5, 9, 4)
                             for t in range(study.PERIODS)), 9)
        for rule in ("periodic", "adaptive"):
            self.assertFalse(study.buy_report(rule, 10, 8, 0.5, 9, 4))
            self.assertFalse(study.buy_report(rule, 35, 0, 0.5, 9, 4))
