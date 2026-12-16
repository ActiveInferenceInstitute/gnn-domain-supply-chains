"""Pure, batched JAX policies. Kernels consume only observations and disclosed parameters."""

from itertools import product

import jax

import jax.numpy as jnp

from jax import lax

jax.config.update("jax_enable_x64", True)

def as_float(x):
    return jnp.asarray(x, dtype=jnp.float64)

def batched(fn, *inputs):
    """Map observations over the seed axis, holding policy settings fixed."""
    values = jax.jit(jax.vmap(fn))(*inputs)
    return jax.device_get(values).tolist()

def supply(rows, p, proposed):
    capacity = p["capacity"]
    # Stable option order resolves loss ties by quantity and then lexicographically.
    orders = jnp.asarray([(i, total - i) for total in range(capacity + 1) for i in range(total + 1)])
    bits = jnp.asarray(list(product((False, True), repeat=3)))
    rates = as_float([p["spike_a"], p["spike_b"], p["acceptance"] if proposed else 0])
    probabilities = jnp.prod(jnp.where(bits, rates, 1 - rates), axis=1)
    scenarios = jnp.column_stack((jnp.where(bits[:, :2], p["high"], p["low"]), bits[:, 2]))

    def step(old, order, demand):
        stock = old + order
        sales = jnp.minimum(stock, demand[:2])
        substitution = jnp.minimum(demand[0] - sales[0], stock[1] - sales[1]) * demand[2]
        sales = sales.at[1].add(substitution)
        carry = stock - jnp.maximum(old, sales)
        expired = jnp.sum(jnp.maximum(0, old - sales))
        unmet = jnp.sum(demand[:2] - sales)
        return carry, expired, unmet

    def policy(records):
        def day(old, item):
            index, closing = item
            future = jnp.where(index == p["days"] - 1, p["waste_cost"], p["carry_cost"])

            def loss(order):
                carry, expired, unmet = jax.vmap(step, (None, None, 0))(old, order, scenarios)
                cost = (
                    p["waste_cost"] * expired + p["shortage_cost"] * unmet + future * carry.sum(axis=1)
                )
                risk = p["order_cost"] * order.sum() + jnp.sum(probabilities * cost)
                return jnp.where(old.sum() + order.sum() <= capacity, risk, jnp.inf)

            selected = orders[jnp.argmin(jax.vmap(loss)(orders))]
            # Closing information updates tomorrow's inventory only.
            return step(old, selected, closing)[0], selected

        return lax.scan(day, jnp.zeros(2, dtype=jnp.int64), (jnp.arange(p["days"]), records))[1]

    records = jnp.asarray([o["closing_records"] for o in rows], dtype=jnp.int64)
    return [{"orders": v} for v in batched(policy, records)]

KERNELS = {"supply-chains": supply}
