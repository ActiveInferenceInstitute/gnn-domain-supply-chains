"""Independent service-date draw and backward simulation of a reversible chain."""
from random import Random


def generate(seed, p):
    rng = Random(seed)
    states = [rng.getrandbits(1)]
    for _ in range(p["due"]):
        states.append(states[-1] ^ int(rng.random() < 1-p["persistence"]))
    states.reverse()
    reports = [state ^ int(rng.random() < 1-p["accuracy"]) for state in states]
    return dict(regimes=states, signals=reports)


def score(world, decision, p):
    target = (p["low"], p["high"])[world["regimes"][-1]]
    t, s = decision["order_time"], decision["purchase"]
    if s is not None and (t is None or s + p["report_lag"] > t):
        raise ValueError("purchase cannot inform order")
    delivered = 0 if t is None or t > p["due"] - p["lead"] else decision["quantity"]
    sold = min(delivered, target)
    holding = (delivered - sold) * p["holding_cost"]
    shortage = (target - sold) * p["shortage_cost"]
    fees = int(s is not None) * p["report_fee"]
    return dict(score=holding+shortage+fees, recovery=delivered+target-2*sold,
                holding=holding, shortage=shortage, fee=fees)


def diagnostics(op):
    base = op.SPEC["parameters"]
    output = {}
    for lag in (1, 2):
        for lead in (2, 5, 6, 8):
            p = base | dict(report_lag=lag, lead=lead)
            values = []
            for arm in (op.SPEC["baseline"], op.SPEC["proposal"]):
                risk = 0
                for flag in (0, 1):
                    obs = op.observe(dict(signals=[flag]*(p["due"]+1)), p)
                    d = op.decide(obs, p, arm)
                    s = d["purchase"]
                    prob = .5 if s is None else (p["accuracy"] if flag else 1-p["accuracy"])
                    for _ in range(0 if s is None else p["due"]-s):
                        prob = prob*p["persistence"]+(1-prob)*(1-p["persistence"])
                    for state, mass in enumerate((1-prob, prob)):
                        risk += .5*mass*score(dict(regimes=[state]), d, p)["score"]
                values.append(risk)
            output[f"gain_lag{lag}_lead{lead}"] = values[0]-values[1]
    return output
