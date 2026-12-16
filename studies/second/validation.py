"""A queue of dated units makes expiration and horizon charges observable."""
from collections import deque
from itertools import product
from math import sqrt
from random import Random
from statistics import fmean, stdev


def generate(seed, p):
    rng = Random(seed)
    n = p["days"]
    columns = [rng.choices((p["low"], p["high"]), (1-p[k], p[k]), k=n)
               for k in ("spike_a", "spike_b")]
    columns.append(rng.choices((False, True), (1-p["acceptance"], p["acceptance"]), k=n))
    return dict(demand=[list(row) for row in zip(*columns)])


def _day(stock, order, demand, t, cap):
    for queue, n in zip(stock, order, strict=True):
        queue.extend([t] * n)
    if sum(map(len, stock)) > cap or min(order) < 0:
        raise ValueError("invalid shelf inventory")
    missed = []
    for queue, n in zip(stock, demand[:2], strict=True):
        sold = min(len(queue), n)
        for _ in range(sold):
            queue.popleft()
        missed.append(n-sold)
    subs = min(missed[0], len(stock[1])) if demand[2] else 0
    for _ in range(subs):
        stock[1].popleft()
    expired = 0
    for queue in stock:
        while queue and queue[0] < t:
            queue.popleft()
            expired += 1
    return sum(missed)-subs, subs, expired


def score(world, decision, p):
    stock = deque(), deque()
    unmet = substitutes = expired = purchases = held = requests = 0
    for t, (demand, order) in enumerate(zip(world["demand"], decision["orders"], strict=True)):
        lost, subs, outdated = _day(stock, order, demand, t, p["capacity"])
        unmet += lost
        substitutes += subs
        expired += outdated
        purchases += sum(order)
        requests += sum(demand[:2])
        held += sum(map(len, stock))
    terminal = sum(map(len, stock))
    held -= terminal
    waste = expired + terminal
    if purchases != requests-unmet+waste:
        raise ArithmeticError("unit balance")
    costs = dict(ordering=purchases*p["order_cost"], carry=held*p["carry_cost"],
                 shortage=unmet*p["shortage_cost"], disposal=waste*p["waste_cost"])
    return dict(score=sum(costs.values()), recovery=unmet, substitutions=substitutes,
                expired=expired, terminal=terminal, discarded=waste, ordered=purchases, **costs)


def _reachable(op, p):
    states = {((0, 0), (0, 0))}
    unequal = 0
    for t in range(p["days"]):
        next_states = set()
        for pair in states:
            orders = [op._orders(old, p, arm, t == p["days"]-1)
                      for old, arm in zip(pair, (op.SPEC["baseline"], op.SPEC["proposal"]))]
            unequal += int(orders[0] != orders[1])
            for demand in product((p["low"], p["high"]), (p["low"], p["high"]), (False, True)):
                out = []
                for old, order in zip(pair, orders):
                    stock = [deque([t-1]*n) for n in old]
                    _day(stock, order, demand, t, p["capacity"])
                    out.append(tuple(map(len, stock)))
                next_states.add(tuple(out))
        states = next_states
    return unequal


def diagnostics(op):
    p = op.SPEC["parameters"]
    out = {}
    diffs = []
    for seed in range(60000, 60128):
        w = op.generate(seed, p)
        obs = op.observe(w, p)
        a, b = [score(w, op.decide(obs, p, arm), p)
                for arm in (op.SPEC["baseline"], op.SPEC["proposal"])]
        diffs.append({k: b[k]-a[k] for k in a})
    for name in diffs[0]:
        data = [r[name] for r in diffs]
        out["delta_"+name] = fmean(data)
        out["se_"+name] = stdev(data)/sqrt(len(data))
    for setting, updates in op.SPEC["settings"].items():
        out[setting+"_unequal_order_states"] = _reachable(op, p | updates)
    for capacity, acceptance in product((7, 8), (.18, .80)):
        out[f"cap{capacity}_rate{acceptance}_unequal"] = _reachable(
            op, p | dict(capacity=capacity, acceptance=acceptance))
    return out
