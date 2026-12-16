"""Perishable two-product inventory with a one-way substitute."""

from itertools import product
from random import Random

SPEC = dict(
    name="Expiry and substitution in replenishment",
    question="Can stocking a flexible substitute reduce lost sales without increasing expiry costs?",
    unit="lost-sales and waste cost per shop episode",
    direction="min", baseline="separate_stock", proposal="substitution_stock",
    latent="shop_demand", observation="inventory_and_sales", action="joint_replenishment",
    mechanism="A joint one-day stocking rule anticipates one-way substitution and consumes old stock first.",
    stress="Substitution acceptance falls while the preferred product faces more demand spikes.",
    recovery="Units left unserved after actual substitution.",
    limitation="Zero replenishment lead time and an exogenous all-or-none substitution event omit customer learning.",
    parameters=dict(days=9, capacity=8, low=2, high=5, spike_a=0.38,
                    spike_b=0.25, acceptance=0.80, shortage_cost=4, waste_cost=2,
                    carry_cost=0.8, order_cost=0.6),
    settings=dict(development=dict(acceptance=0.30), mechanism=dict(),
                  stress=dict(acceptance=0.18, spike_a=0.68, capacity=7, waste_cost=3)),
)


def generate(seed, p):
    rng = Random(seed)
    days = [[p["high"] if rng.random() < p[key] else p["low"] for key in ("spike_a", "spike_b")]
            + [rng.random() < p["acceptance"]] for _ in range(p["days"])]
    return dict(demand=days)


def observe(world, p):
    # Closing records include attempted purchases and a cohort-wide substitution
    # preference survey. The stocking rule receives only opening inventory.
    return dict(closing_records=[list(row) for row in world["demand"]])


def transition(old, order, demand):
    pre = [old[i] + order[i] for i in range(2)]
    sales = [min(pre[i], demand[i]) for i in range(2)]
    if demand[2]:
        sales[1] += min(demand[0] - sales[0], pre[1] - sales[1])
    unmet = demand[0] + demand[1] - sum(sales)
    expire = sum(max(0, old[i] - sales[i]) for i in range(2))
    carry = tuple(pre[i] - max(old[i], sales[i]) for i in range(2))
    return carry, expire, unmet


def _orders(old, p, arm, final_day):
    acceptance = p["acceptance"] if arm == "substitution_stock" else 0
    scenarios = []
    for high_a, high_b, substitutes in product((False, True), repeat=3):
        chance = ((p["spike_a"] if high_a else 1 - p["spike_a"])
                  * (p["spike_b"] if high_b else 1 - p["spike_b"])
                  * (acceptance if substitutes else 1 - acceptance))
        if chance:
            scenarios.append((chance, (p["high"] if high_a else p["low"],
                                       p["high"] if high_b else p["low"], substitutes)))

    def expected_loss(order):
        value = p["order_cost"] * sum(order)
        for probability, demand in scenarios:
            carry, expire, unmet = transition(old, order, demand)
            fresh_cost = p["waste_cost"] if final_day else p["carry_cost"]
            value += probability * (p["waste_cost"] * expire + p["shortage_cost"] * unmet
                                    + fresh_cost * sum(carry))
        return value, sum(order), order

    free = max(0, p["capacity"] - sum(old))
    options = ((a, b) for a in range(free + 1) for b in range(free - a + 1))
    return min(options, key=expected_loss)


def decide(obs, p, arm):
    old = (0, 0)
    orders = []
    for day in range(p["days"]):
        order = _orders(old, p, arm, day == p["days"] - 1)
        orders.append(list(order))
        old, _, _ = transition(old, order, obs["closing_records"][day])
    return dict(orders=orders)


def score(world, decision, p):
    old = (0, 0)
    cost = unmet_total = 0
    for day, (order, demand) in enumerate(zip(decision["orders"], world["demand"])):
        old, expire, unmet = transition(old, order, demand)
        final_day = day == p["days"] - 1
        fresh_cost = p["waste_cost"] if final_day else p["carry_cost"]
        cost += (p["order_cost"] * sum(order) + p["waste_cost"] * expire
                 + p["shortage_cost"] * unmet + fresh_cost * sum(old))
        unmet_total += unmet
    return dict(score=cost, recovery=unmet_total)
