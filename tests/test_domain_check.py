import unittest
from dataclasses import replace
from itertools import chain

from scripts.domain_check import BLOCKS, FIRST, INTERVAL, ROOT, calendar, measure, recompute, study
from src.gnn_supply_chains.binding import FIXTURE, load_config
from src.gnn_supply_chains.orders import demand_events
from src.gnn_supply_chains.pipeline import replay
from src.gnn_supply_chains.policies import Policy


class PurchasePhaseTests(unittest.TestCase):
    def test_partition_and_price(self):
        calendars = [calendar(phase) for phase in range(INTERVAL)]
        self.assertEqual([len(weeks) for weeks in calendars], [BLOCKS] * INTERVAL)
        self.assertEqual(sorted(chain.from_iterable(calendars)), list(range(FIRST, FIRST + 48)))
        data = study()["measures"]
        delta = [row["mean_cost_delta"] for row in data["by_phase"]]
        self.assertLess(delta[0], 0)
        self.assertGreater(delta[-1], 0)
        self.assertEqual({row["fees"] for path in data["rows"] for row in path["phase"]}, {72})

    def test_override_preserves_default_views_for_the_original_calendar(self):
        config = load_config(FIXTURE)
        demand = demand_events(config, seed=0)
        original = frozenset(range(config.report_cycle, config.weeks, config.report_cycle))
        self.assertEqual(
            replay(config, demand, Policy.BELIEF, True),
            replay(config, demand, Policy.BELIEF, True, report_weeks=original),
        )
        with self.assertRaises(ValueError):
            measure(config, demand, frozenset({config.weeks}))
        shorter = replace(config, weeks=16)
        masked, truth = replay(shorter, demand[:16], Policy.BELIEF, False, report_weeks=frozenset({5}))
        self.assertFalse(truth["reports"])
        self.assertFalse(masked["frames"][4]["desks"][1]["decision"]["request_report"])

    def test_reproduction(self):
        self.assertEqual(recompute(), (ROOT / "evidence/domain-check.json").read_bytes())
