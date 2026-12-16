# Inventory and delayed information in a four-stage pipeline

## GNNSection
Procedural multi-agent generative process

## GNNVersionAndFlags
GNN v1
Project-specific procedural bindings

## ModelName
Inventory and delayed information in a four-stage pipeline

## ModelAnnotation
Agents choose a nonnegative order quantity and optionally purchase a delayed report. The physical state has separate stock, transport and queued order lots. The report is an optional timestamped snapshot of the retailer's demand. A high-regime belief uses the implied low-regime complement.

## StateSpaceBlock
demand[52,type=int]
orders[3,52,4,type=int]
shipment[3,52,4,type=int]
stock[3,52,4,type=int]
arrivals[3,52,4,type=int]
backlog[3,52,4,type=int]
fulfillment[3,52,4,type=int]
report[3,52,4,type=int]
beliefHigh[3,52,4,type=float]
ordered[3,52,4,type=int]
query[3,52,4,type=int]
cost[3,type=int]

## AxisBindings
week=52:weekly_clock
stage=4:STAGES
policy=3:Policy
regime=2:Config.demand_low,Config.demand_high

## FactorBindings
demand=demand_events
orders=Message.quantity
shipment=Shipment.quantity
stock=View.stock
arrivals=View.arrivals
backlog=View.backlog
fulfillment=fulfill
report=Report.quantity
beliefHigh=Decision.high_probability
ordered=Decision.quantity
query=Decision.request_report
cost=score

## Connections
demand>orders
ordered>orders
orders>backlog
arrivals>stock
stock>fulfillment
backlog>fulfillment
fulfillment>shipment
shipment>arrivals
demand>report
query>report
report>beliefHigh
orders>beliefHigh
beliefHigh>ordered
stock>ordered
backlog>ordered
stock>cost
backlog>cost
query>cost

## PriorBindings
high_prior=Config.high_prior
initial_on_hand=Config.initial_on_hand
initial_open_orders=Config.initial_open_orders
controller=Controller.initialize

## InitialParameterization
weeks=52
delivery_delay=2
message_delay=1
initial_on_hand=[12,12,12,12]
initial_outbound=[4,4,4,4]
initial_pipeline=[[4,4,4,4]]
initial_orders=[[4,4,4,4]]
demand_low=4
demand_high=8
change_week=9
demand_jitter=0
warmup=4
holding_rate=1
backlog_rate=3
report_price=2
report_cycle=4
order_cap=30
cover_weeks=6
forecast_gain=0.4
high_prior=0.1
regime_hazard=0.05
order_likelihood_scale=4.0
report_likelihood_scale=0.8

## ActionSpace
quantity=Decision.quantity
report=Decision.request_report
base_stock
forecast
belief

## Time
DiscreteTime
ModelTimeHorizon=52
TimeUnit=week

## Equations
stockAfterReceipts[t,e] = stock[t-1,e] + arrivals[t,e]
fulfillment[t,e] = min(stockAfterReceipts[t,e], backlog[t-1,e] + orders[t,e])
stock[t,e] = stockAfterReceipts[t,e] - fulfillment[t,e]
backlog[t,e] = backlog[t-1,e] + orders[t,e] - fulfillment[t,e]
position[t,e] = stock[t,e] + ownOpenOrders[t,e] - backlog[t,e]
ordered[t,e] = clip(round(coverWeeks * expectedDemand[t,e]) - position[t,e], 0, orderCap)

## Footer
Transport is timestamped at dispatch, and ordered units enter transport only after upstream fulfillment or external production. A report is absent until a bought request reaches its delivery week. Belief is defined only for the belief policy. On-hand stock and goods in transit are separately conserved.
