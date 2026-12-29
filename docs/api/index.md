# Supply-chain replay API

These Python modules are local to this repository. Their interfaces can change. Run Python 3.14 or 3.15 from the repository root. Replay uses only the standard library.

## Load and replay

- [`load_config(path: Path)`](../../src/gnn_supply_chains/orders.py) reads JSON into a frozen `Config`. It requires the exact config-v1 fields, rejects duplicate keys, and validates the four-stage quantity vectors, demand settings and warm-up. Both delays are positive integers no greater than the fixture horizon. `initial_pipeline` has `delivery_delay - 1` rows, `initial_orders` has `message_delay` rows, and `initial_outbound` is a separate four-stage vector.
- [`replay_prefix(config, demand, mode, shared_reports, *, report_weeks=None)`](../../experiment.py) runs one [`Policy`](../../src/gnn_supply_chains/policies.py) chosen from `BASE_STOCK`, `FORECAST`, or `BELIEF`. Pass a tuple of exactly `config.weeks` nonnegative integer customer requests. Start with a loaded config and change `weeks` to a positive integer. Both delays can exceed this shorter horizon. The helper checks the horizon, positive integer delays and initial queue lengths before calling the [registered engine](../../src/gnn_supply_chains/pipeline.py), which assumes these inputs are valid. An optional `report_weeks` overrides the periodic clock with a `frozenset[int]` of purchase weeks in `1..(weeks - message_delay)`. Policy eligibility and `shared_reports` still apply.
- [`run(config, seed, shared_reports=True)`](../../src/gnn_supply_chains/simulation.py) is the fixture-based alternative. It samples one demand tuple and reuses it for every policy. It returns `(public, evaluator)` envelopes with parallel `runs` lists; `evaluator` also contains the full `demand` tuple and each evaluator run has `scores`. Use the loaded full-horizon config for this call, which scores after warm-up.

## What each desk can see

Desk indices follow `STAGES`: retailer, wholesaler, distributor, factory. Each week, shipments arrive first and each desk serves its backlog and newly received requests first-in, first-out. Only then does the policy receive its immutable local [`View`](../../src/gnn_supply_chains/orders.py): `week`, `stage`, post-fulfillment `stock` and `backlog`, that week's `orders` and `arrivals`, and its delivered `reports` (an empty tuple if none).

`orders` is current customer demand at the retailer but a downstream desk's replenishment order at every other desk. An issued order reaches its supplier at `week + message_delay`; it is not physical inventory. Goods arrive `delivery_delay` weeks **after dispatch**, not after the order was placed. A supplier may have to wait for stock before dispatching; the factory's external supplier instead produces when its order reaches it. The controller can track outstanding orders using its initialized order book, previous actions, and own arrivals; it cannot see exact shipment locations or other desks' inventory.

Only upstream `BELIEF` desks can buy reports when `shared_reports` is enabled. A purchase is charged that week and captures that week's retailer demand, but only the buyer sees it at `week + message_delay`. A delivered report gives `source_week`, `delivered_week`, `quantity`, `price`, and `channel` (`retailer-final-demand`). Shortening the horizon removes purchases and fees for reports that would arrive after the new cutoff. Keep only eligible dates in an explicit purchase calendar. See [weekly event order and metrics](../methods.md) for the sequence and accounting.

## Return values and the evaluator boundary

`replay_prefix` returns `(public, evaluator)`, two in-memory dictionaries for one policy.

| Dictionary | Contents |
| --- | --- |
| `public` | `policy`, weekly `frames`, and `outcome` (`status`, `weeks`, `final_on_hand`, `final_backlog`). Each frame has `week` and stage-ordered `desks`, each with `view`, `decision`, and `costs`. |
| `evaluator` | `policy`, `initial_goods`, weekly `ledger`, and separate `shipments`, `orders`, and `reports` records. Ledger rows contain `week`, stage-ordered `on_hand` and `backlog`, total `in_transit`, `production`, `customer_deliveries`, and dated `fulfillment` lots. |

The public trace combines all desks' views **after** the run; a policy receives only its own view, not the trace or evaluator records. The evaluator ledger distinguishes goods from open requests: on-hand plus in-transit goods equal initial goods plus cumulative production minus cumulative customer deliveries. Goods still in transit at the end retain their due dates in `shipments` and count in the final `in_transit` balance.

## Two-week example

Run this from the repository root. It reads [the synthetic small fixture](../../fixtures/small.json), keeps its initial inventory and delays, and replays just two weeks with explicit demand. It checks that the wholesaler sees the retailer's delayed order and the one-week-old demand report. It also checks that pending shipments still count as in-transit inventory. The call writes no files.

```python
from dataclasses import replace
from pathlib import Path

from experiment import replay_prefix
from src.gnn_supply_chains.orders import load_config
from src.gnn_supply_chains.policies import Policy

config = replace(load_config(Path("fixtures/small.json")), weeks=2)
public, evaluator = replay_prefix(config, (4, 8), Policy.BELIEF, True, report_weeks=frozenset({1}))
week1, week2 = public["frames"]
retailer, wholesaler = week2["desks"][:2]
view = wholesaler["view"]
assert retailer["view"]["orders"] == 8
assert view["orders"] == week1["desks"][0]["decision"]["quantity"]
report, = view["reports"]
assert (report["source_week"], report["delivered_week"], report["quantity"]) == (1, 2, 4)
pending = sum(s["quantity"] for s in evaluator["shipments"] if s["due_week"] > 2)
assert pending == evaluator["ledger"][-1]["in_transit"] > 0
print(f"Week 2: wholesaler order {view['orders']}, report {report['quantity']} from week 1")
```
