"""Primary-study decision policies. Only the GNN observation branch reaches these kernels."""

from itertools import product

import jax

from jax import lax

import jax.numpy as jnp

import numpy as np

jax.config.update("jax_enable_x64", True)

def _batch(fn, *values):
    arrays = jax.jit(jax.vmap(fn))(*(jnp.asarray(v) for v in values))
    return jax.tree.map(lambda v: np.asarray(v).tolist(), arrays)

def supply(rows, p, proposed):
    cutoff = p["due"] - p["lead"]
    if cutoff < 0:
        return [dict(purchase=None, quantity=0, order_time=None) for _ in rows]
    latest = cutoff - p["report_lag"]
    snapshot = latest if proposed else 0
    choices = jnp.array([p["low"], p["high"]])

    def plan():
        posterior_shift = (p["accuracy"] - 0.5) * jnp.power(
            2 * p["persistence"] - 1, p["due"] - snapshot
        )
        high = 0.5 + posterior_shift * jnp.array([0, -1, 1])
        costs = (p["high"] - p["low"]) * jnp.stack(
            [p["shortage_cost"] * high, p["holding_cost"] * (1 - high)], 1
        )
        optimum = costs.min(axis=1)
        buy = (0 <= snapshot <= latest) & (optimum[1:].mean() + p["report_fee"] < optimum[0])
        return buy, choices[jnp.argmin(costs, axis=1)]

    buy, table = jax.jit(plan)()
    purchase = snapshot if bool(buy) else None
    indices = []
    for obs in rows:
        i = 0
        if purchase is not None:
            reply = obs["responses"][str(purchase)]
            if reply["release"] <= cutoff:
                i = int(reply["report"]) + 1
        indices.append(i)
    return [
        dict(purchase=purchase, order_time=cutoff, quantity=q)
        for q in _batch(lambda i: table[i], indices)
    ]

KERNELS = {"supply-chains": supply}
