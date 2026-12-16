import unittest
from copy import deepcopy

from studies.primary import operators as a
from studies.second import operators as b


class SupplyStudies(unittest.TestCase):
    def test_report_decay_cutoff_and_stock_ledger(self):
        p = a.SPEC["parameters"] | dict(due=4, lead=1, report_lag=1,
                                       persistence=0.75, accuracy=1, report_fee=0.1)
        self.assertAlmostEqual(a.forecast(1, 2, p), 0.625)
        self.assertAlmostEqual(a.forecast(0, 2, p), 0.375)
        w = dict(regimes=[0, 0, 0, 1, 1], signals=[0] * 5)
        obs = a.observe(w, p)
        self.assertEqual(set(obs["responses"]), {"0", "1", "2"})
        opening = a.decide(obs, p, "opening_report")
        latest = a.decide(obs, p, "deadline_report")
        self.assertEqual(opening, dict(purchase=None, order_time=3, quantity=14))
        self.assertEqual(latest, dict(purchase=2, order_time=3, quantity=4))
        self.assertEqual(a.score(w, latest, p), dict(score=30.1, recovery=10))
        blocked = p | dict(lead=4, report_lag=2)
        self.assertIsNone(a.decide(a.observe(w, blocked), blocked, "deadline_report")["purchase"])

    def test_purchases_do_not_use_unbought_signals_or_hidden_regimes(self):
        p = a.SPEC["parameters"]
        w = dict(regimes=[0] * 8, signals=[0] * 8)
        visible = a.observe(w, p)
        first = a.decide(visible, p, "deadline_report")
        changed = deepcopy(w)
        changed["regimes"] = [1] * 8
        changed["signals"][0] = 1
        self.assertEqual(a.decide(a.observe(changed, p), p, "deadline_report"), first)
        changed["signals"][first["purchase"]] = 1
        second = a.decide(a.observe(changed, p), p, "deadline_report")
        self.assertEqual(second["purchase"], first["purchase"])
        self.assertNotEqual(second["quantity"], first["quantity"])

    def test_expiry_cost_and_substitution(self):
        p = b.SPEC["parameters"] | dict(days=2, shortage_cost=4, waste_cost=2,
                                       carry_cost=1, order_cost=0.5)
        w = dict(demand=[[3, 1, True], [2, 0, False]])
        d = dict(orders=[[1, 4], [1, 0]])
        self.assertEqual(b.transition((0, 0), (1, 4), (3, 1, True)), ((0, 1), 0, 0))
        self.assertEqual(b.score(w, d, p), dict(score=10.0, recovery=1))
        q = p | dict(acceptance=0)
        self.assertEqual(b.decide(b.observe(w, q), q, "separate_stock"),
                         b.decide(b.observe(w, q), q, "substitution_stock"))

    def test_opening_order_is_invariant_to_closing_demand(self):
        p = b.SPEC["parameters"]
        w = b.generate(37, p)
        changed = deepcopy(w)
        changed["demand"][0][0] += 30
        for arm in ("separate_stock", "substitution_stock"):
            self.assertEqual(b.decide(b.observe(w, p), p, arm)["orders"][0],
                             b.decide(b.observe(changed, p), p, arm)["orders"][0])
