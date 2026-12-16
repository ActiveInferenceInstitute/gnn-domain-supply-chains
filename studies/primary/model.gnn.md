# Report timing against the replenishment clock

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Report timing against the replenishment clock

## ModelAnnotation
Does buying a report at the latest actionable snapshot reduce stock imbalance? The report snapshot shifts toward fulfillment while delivery still precedes the ordering cutoff. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
demand_regimes[1,type=float]
purchased_demand_report[1,type=float]
purchase_and_order[1,type=float]
outcome[1,type=float]

## Connections
demand_regimes>purchased_demand_report
purchased_demand_report>purchase_and_order
purchase_and_order>outcome
demand_regimes>outcome

## InitialParameterization
due=7
lead=2
report_lag=1
persistence=0.92
accuracy=0.87
low=4
high=14
shortage_cost=3
holding_cost=2
report_fee=1

## Equations
purchased_demand_report=observe(demand_regimes)
purchase_and_order=decide(purchased_demand_report)
outcome=score(demand_regimes,purchase_and_order)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
demand_regimes=HiddenState
purchased_demand_report=Observation
purchase_and_order=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
