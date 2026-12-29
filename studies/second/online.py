"""Settle demand only after the opening stock order has been committed."""

from .operators import _orders, transition

POLICY_PARAMETERS = (
    "days",
    "capacity",
    "low",
    "high",
    "spike_a",
    "spike_b",
    "acceptance",
    "shortage_cost",
    "waste_cost",
    "carry_cost",
    "order_cost",
)


def decide(view, p, arm):
    return list(_orders(view["inventory"], p, arm, view["day"] == p["days"] - 1))


def play(world, p, arm, choose):
    inventory = (0, 0)
    orders = []
    for day in range(p["days"]):
        action = choose(dict(day=day, inventory=list(inventory)))
        if type(action) not in (list, tuple):
            raise ValueError("invalid stock order")
        order = list(action)
        if (
            len(order) != 2
            or any(type(n) is not int or n < 0 for n in order)
            or sum(order) + sum(inventory) > p["capacity"]
        ):
            raise ValueError("invalid stock order")
        orders.append(order)
        if day + 1 < p["days"]:
            inventory, _, _ = transition(inventory, order, world["demand"][day])
    return dict(orders=orders)
