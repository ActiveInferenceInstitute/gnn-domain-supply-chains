import json
import unittest
from copy import deepcopy
from pathlib import Path

from scripts.robustness import report_sensitivity


class RobustnessTests(unittest.TestCase):
    def setUp(self):
        root = Path(__file__).resolve().parents[1]
        self.pilot = json.loads((root / "evidence/pilot.json").read_text())

    def test_report_accounting_and_service(self):
        result = report_sensitivity(self.pilot)
        scenarios = result["outputs"]["price_scenarios"]
        self.assertEqual(result["panel"]["values"], [147.5, 164, 180.5, 213.5, 279.5])
        self.assertEqual([row["less_costly_paths"] for row in scenarios], [1, 1, 0, 0, 0])
        # Base costs and full-price totals are independently summed over the ten paths.
        self.assertEqual(result["outputs"]["scored_purchases"], 330)
        self.assertEqual(result["outputs"]["total_operating_cost_difference"], 1475)
        self.assertAlmostEqual(result["outputs"]["break_even_price"], -1475 / 330)
        self.assertEqual(result["outputs"]["total_immediate_units_difference"], -6)
        self.assertEqual(scenarios[1]["cost_differences_by_seed"][5], -1.5)

    def test_unmatched_demand_and_fractional_purchase_rejected(self):
        unmatched = deepcopy(self.pilot)
        unmatched["episodes"][0]["conditions"]["belief"]["scores"]["customer_requested_units"] += 1
        with self.assertRaisesRegex(ValueError, "matched demand"):
            report_sensitivity(unmatched)
        self.pilot["episodes"][0]["conditions"]["belief"]["scores"]["costs"]["reporting"] += 1
        with self.assertRaisesRegex(ValueError, "valid scored purchase count"):
            report_sensitivity(self.pilot)
