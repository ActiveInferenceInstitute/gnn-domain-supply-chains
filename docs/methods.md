# Pipeline replay methods

The experiment simulates the retailer, wholesaler, distributor, and factory for 52 weeks. Customer demand rises from four to eight units at week 9 in the default fixture. Each desk begins with 12 units on hand. Each destination has four units in transport due at week 1 and four outbound units dispatched at week 0 and due at week 2. The initialized order-message queue also contains a four-unit order from every desk due at week 1. The first two sets are physical goods and enter the 80-unit initial inventory total. The order-message queue contains claims on future replenishment.

The [fixture loader](../src/gnn_supply_chains/orders.py) requires positive integer `delivery_delay` and `message_delay` values no greater than `weeks`, with `delivery_delay - 1` rows in `initial_pipeline` and `message_delay` rows in `initial_orders`. [`replay_prefix()`](../experiment.py) checks the same delay types, positivity and queue lengths while allowing a positive replay horizon shorter than either delay. Shipments due after the last replayed week keep their due dates in the evaluator's shipment records and still count in the final `in_transit` balance.

## Weekly event order

1. Receive all shipments whose due week matches the clock. The `delivery_delay` is measured from dispatch, which follows upstream fulfillment or external production. In the default fixture, a shipment first becomes available two weeks after dispatch.
2. Admit the retailer's final demand and each supplier's order messages whose due week matches the clock. The factory's supplier is an external producer. It creates goods when a factory order reaches it and places them in transport, with the same delay as shipments within the chain.
3. Enqueue positive incoming quantities and serve existing and new requests first-in, first-out. An older lot retains priority after partial shipment. Every stage has one incoming order source, so same-week requests are treated as one aggregated lot. Fulfillment moves units into transport or, at the retailer, out of the chain into the customer boundary. Record the end-of-week stock and backlog before the next orders are issued.
4. Deliver any eligible purchased reports to their addressed desks. In each immutable local view, the received order is the retailer's demand or a neighbor's delayed order. The other physical fields are own stock, own backlog and own arrivals. A missing report is represented by an empty sequence and contributes no likelihood. Policies can infer open order quantities from their initialized order ledger, past order actions and observed receipts. Exact goods locations, other desks' states, future orders and the evaluator demand path stay outside the view.
5. Decide a bounded nonnegative order and whether to request a report. An order of zero represents waiting. Quantity ties round to the even integer before capping. Orders enter the upstream message queue. A report purchase captures this week's retailer demand through the named retailer channel and charges the buyer immediately. Both orders and reports arrive after `message_delay` weeks (one week in the default fixture). Each report records its origin and delivery ticks, price and destination. Report requests that would arrive after the horizon are unavailable.
6. Record holding, backlog, and report costs, along with external production and final deliveries. The audit checks that on-hand plus in-transit goods equal initial physical goods plus cumulative production minus cumulative customer deliveries.

## Independent metrology

Compute order amplification as population variance of issued orders divided by population variance of realized customer demand for the same weeks. A flat denominator yields null. Immediate fill counts each unit sold the week its customer request entered the queue and divides by issued demand. Holding and backlog costs accumulate in credits per item-week. Reporting cost accumulates per purchase. The methods test independently computes variance from integer sums and reconstructs immediate fill from the customer queue. It also verifies transport and message due dates, stock balances and the exact hand-computed partial-demand example.

At a fixed horizon, changing future demand preserves earlier observations and actions. Shortening the horizon can cancel purchases and fees for reports that would arrive after the new cutoff. A disabled report channel preserves the path of both controllers that never use the channel. Reporting policy comparisons share the same exogenous demand. A different seed has no effect in the default fixture because its jitter is zero. The development pilot uses secondary matched paths with jitter of one unit and stores each realized series in `evidence/pilot.json`. The local book assumes initialized shipment entitlements and full fulfillment over time, with no physical loss or order cancellations.

## Scope

This first experiment has fixed physical and information delays, an unrestricted external producer, a single deterministic regime transition and a heuristic periodic purchase rule. The model uses likelihood weights for two demand regimes. The arrival timing itself has no latent regime in this version. The 30-unit order ceiling and common target coverage are part of the comparison. For a follow-up, a service-matched evaluation should freeze held-out demand and delay regimes and compare bounded forecast baselines at the same service targets.

## Independent GNN reader check

For the source check, set `GNN` to the standalone Generalized Notation Notation checkout at `574a43ed25670d52e1e6c0a8418ab25cb2f47041`. Run `python3 -I bind.py "$GNN"` for the original v1 control and `python3 -I scripts/verify_model.py "$GNN"` for the new domain declaration. Each command authenticates the parser files against the repository pin before loading them. The domain record in `models/domain-reader.json` captures source digest, declared axes, parameter names and connection count. Parsing establishes the declared graph structure. Tests and independent calculations separately exercise the executable semantics.

## From a binary signal to a replenishment decision

The [generic control](../models/reference.gnn.md) treats a large order as an observation about a latent demand regime. In the [chain](../models/four-stage.gnn.md) that observation can be a neighboring controller's reaction to inventory depletion. The report channel conveys dated consumer demand and can change the next action. Repricing a fixed ledger and changing the purchase clock are consequently different interventions.

Run `python3 scripts/model_study.py` for the [paired calendar study](../evidence/model-study.json). The `paths` section compares seven intervals at the default step. The `calendar` section reuses two of those arms and moves the step date. Within each pair demand is identical. Across dates only the level schedule changes, keeping the same innovation for each seed and week. Charges are counted by purchase week after warm-up. Early reports can still affect scored states. Comparisons across dates confound signal age with the length of the high-demand period.

## Optional sensing and the domain experiment

The state tracks persistent high demand. A large incoming order can be informative without revealing customer demand. The channel model lacks shipment delays and feedback through upstream inventories. The reference emission channel is offered once on either side of its state transition. Each observation has an illustrative base fee of 0.05 nats. A skipped read leaves the belief unchanged at that instant.

[The model](../models/acquisition.gnn.md) extends the [frozen control](../models/reference.gnn.md). Its reader receipt records the graph variables and edges. [The executable solver](../scripts/acquisition.py) evaluates all 6 deterministic policies, including schedules that ignore the first outcome. It checks the optimum against a separate recursion. The input prior and observation parameters come from the source-bound reference record. Each loss combines terminal log loss and read fees in nats. A positive saving measures the value of waiting for information before committing to a second purchase.

| Multiplier | Early fee | Late fee | Fixed loss | Conditional loss | Saving |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.0000 | 0.0000 | 0.420926 | 0.420926 | 0.000000 |
| 0.5 | 0.0250 | 0.0250 | 0.470926 | 0.470926 | 0.000000 |
| 1 | 0.0500 | 0.0500 | 0.520926 | 0.520926 | 0.000000 |
| 2 | 0.1000 | 0.1000 | 0.583567 | 0.583567 | 0.000000 |
| 4 | 0.2000 | 0.2000 | 0.666925 | 0.666925 | 0.000000 |
| 8 | 0.4000 | 0.4000 | 0.666925 | 0.666925 | 0.000000 |

At the base fees the best fixed schedule scored 0.520926 nats and the conditional rule scored 0.520926 nats. No grid point gave a measurable reduction from conditioning the last purchase on the first outcome. The [branch probabilities and latent-path scores](../evidence/acquisition.json) are reproducible with `python3 scripts/acquisition.py`. Check the regression against the v1 likelihoods in [the reduction test](../tests/test_acquisition.py). The model comparison uses exact enumeration, so the fee grid has no sampling error. Its conclusions depend on the stated channels and prices.
