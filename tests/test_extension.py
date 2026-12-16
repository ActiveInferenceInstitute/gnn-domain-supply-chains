import unittest
from dataclasses import replace

from scripts.extension import ROOT, audit, pair, recompute, with_delay
from src.gnn_supply_chains.binding import FIXTURE, load_config
from src.gnn_supply_chains.orders import demand_events


class ExtensionTests(unittest.TestCase):
    def test_initial_entitlements_are_invariant(self):
        base = load_config(FIXTURE)
        self.assertEqual(with_delay(base, 2), base)
        for delay in (1, 2, 3, 4):
            config = with_delay(base, delay)
            self.assertEqual(len(config.initial_pipeline), delay - 1)
            self.assertEqual(
                tuple(config.initial_open_orders(i) for i in range(4)),
                tuple(base.initial_open_orders(i) for i in range(4)),
            )
            lots = config.initial_pipeline + (config.initial_outbound,)
            self.assertEqual(sum(map(sum, lots)), 32)
            if delay > 1:
                self.assertEqual(lots[:2], ((4,) * 4, (4,) * 4))

    def test_guard_detects_broken_goods_or_customer_ledger(self):
        row = {
            "production": 1,
            "customer_deliveries": 1,
            "backlog": [2],
            "on_hand": [3],
            "in_transit": 1,
        }
        self.assertEqual(audit((3,), [row], 4)["final_goods"], 4)
        for broken in (row | {"in_transit": 2}, row | {"backlog": [0]}):
            with self.assertRaises(ValueError):
                audit((3,), [broken], 4)

    def test_fee_replay_only_changes_cost(self):
        config = with_delay(replace(load_config(FIXTURE), demand_jitter=1), 3)
        path = demand_events(config, 100)
        paid = pair(config, path)
        free = pair(replace(config, report_price=0), path)
        self.assertEqual(
            paid["delta"]["total"] - paid["delta"]["report_fees"], free["delta"]["total"]
        )
        for key in ("holding", "backlog", "immediate", "factory_variance_ratio"):
            self.assertEqual(paid["delta"][key], free["delta"][key])

    def test_saved_evidence(self):
        self.assertEqual(recompute(), (ROOT / "evidence/extension.json").read_bytes())
