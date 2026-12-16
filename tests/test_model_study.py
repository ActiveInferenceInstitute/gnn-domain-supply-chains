import json
import unittest
from dataclasses import replace

from scripts.model_study import FIXTURE, ROOT, compare, load_config


class CalendarTests(unittest.TestCase):
    def test_cycle_beyond_horizon_is_identical_to_masking(self):
        config = load_config(FIXTURE)
        pair = compare(config, 1, config.weeks)
        self.assertEqual(pair["paid"], pair["masked"])
        self.assertEqual(pair["paid"]["reports"], 0)

    def test_scored_purchase_count_uses_purchase_week(self):
        config = load_config(FIXTURE)
        for cycle in (2, 4, 12):
            result = compare(config, 4, cycle)
            eligible = (config.weeks - config.message_delay) // cycle - config.warmup // cycle
            self.assertEqual(result["paid"]["reports"], 3 * eligible)

    def test_pilot_reproduces_and_price_cannot_change_inventory(self):
        config = replace(load_config(FIXTURE), demand_jitter=1)
        baseline = compare(config, 5, 4)["paid"]
        row = json.loads((ROOT / "evidence/pilot.json").read_bytes())["episodes"][5]
        original = row["conditions"]["belief"]["scores"]
        self.assertEqual(baseline["total"], original["total_cost"])
        free = compare(replace(config, report_price=0), 5, 4)["paid"]
        self.assertEqual(free["total"], baseline["operating"])
        self.assertEqual(free["immediate"], baseline["immediate"])

    def test_shifted_steps_preserve_innovations(self):
        config = replace(load_config(FIXTURE), demand_jitter=1)
        early = compare(config, 3, 3)
        late = compare(replace(config, change_week=12), 3, 4)
        self.assertEqual(early["requested"] - late["requested"], 3 * (config.demand_high - config.demand_low))

    def test_invalid_cadence_rejected(self):
        with self.assertRaises(ValueError):
            compare(load_config(FIXTURE), 0, 0)
