# Expiry and substitution in replenishment

## GNNSection
ActInfPOMDP

## GNNVersionAndFlags
GNN v1

## ModelName
Expiry and substitution in replenishment

## ModelAnnotation
Can stocking a flexible substitute reduce lost sales without increasing expiry costs? A joint one-day stocking rule anticipates one-way substitution and consumes old stock first. Each node carries one structured episode. The score node is restricted to evaluation.

## StateSpaceBlock
shop_demand[1,type=float]
inventory_and_sales[1,type=float]
joint_replenishment[1,type=float]
outcome[1,type=float]

## Connections
shop_demand>inventory_and_sales
inventory_and_sales>joint_replenishment
joint_replenishment>outcome
shop_demand>outcome

## InitialParameterization
days=9
capacity=8
low=2
high=5
spike_a=0.38
spike_b=0.25
acceptance=0.8
shortage_cost=4
waste_cost=2
carry_cost=0.8
order_cost=0.6

## Equations
inventory_and_sales=observe(shop_demand)
joint_replenishment=decide(inventory_and_sales)
outcome=score(shop_demand,joint_replenishment)

## Time
Dynamic
DiscreteTime
ModelTimeHorizon=1

## ActInfOntologyAnnotation
shop_demand=HiddenState
inventory_and_sales=Observation
joint_replenishment=Action
outcome=Outcome

## Footer
The episode unfolds inside the declared operators. This graph describes the information available at their boundaries.
