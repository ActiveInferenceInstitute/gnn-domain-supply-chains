"""One irreversible replenishment commitment with a priced Markov demand report."""

from random import Random

SPEC = dict(
    name="Report timing against the replenishment clock",
    question="Does buying a report at the latest actionable snapshot reduce stock imbalance?",
    unit="inventory and report cost per replenishment episode",
    direction="min", baseline="opening_report", proposal="deadline_report",
    latent="demand_regimes", observation="purchased_demand_report", action="purchase_and_order",
    mechanism="The report snapshot shifts toward fulfillment while delivery still precedes the ordering cutoff.",
    stress="Supplier and report delays nearly eliminate the actionable window.",
    recovery="Absolute unit mismatch at the service deadline.",
    limitation="One stockkeeping item, one ordering deadline and known regime persistence omit multi-echelon feedback.",
    parameters=dict(due=7, lead=2, report_lag=1, persistence=0.92, accuracy=0.87,
                    low=4, high=14, shortage_cost=3, holding_cost=2, report_fee=1),
    settings=dict(development=dict(lead=4), mechanism=dict(),
                  stress=dict(lead=5, report_lag=2, persistence=0.78)),
)


def generate(seed, p):
    rng = Random(seed)
    high = rng.randrange(2)
    regimes, signals = [], []
    for _ in range(p["due"] + 1):
        regimes.append(high)
        signals.append(high if rng.random() < p["accuracy"] else 1 - high)
        if rng.random() > p["persistence"]:
            high = 1 - high
    return dict(regimes=regimes, signals=signals)


def observe(world, p):
    # A response envelope can be opened only if its snapshot was purchased.
    # Its delivery clock is part of the public protocol.
    return dict(responses={
        str(snapshot): dict(release=snapshot + p["report_lag"], report=signal)
        for snapshot, signal in enumerate(world["signals"])
        if snapshot + p["report_lag"] <= p["due"] - p["lead"]
    })


def forecast(report, snapshot, p):
    influence = (p["accuracy"] - 0.5) * (2 * p["persistence"] - 1) ** (p["due"] - snapshot)
    return 0.5 + (2 * report - 1) * influence


def _best_order(high_probability, p):
    spread = p["high"] - p["low"]
    costs = ((spread * p["shortage_cost"] * high_probability, p["low"]),
             (spread * p["holding_cost"] * (1 - high_probability), p["high"]))
    return min(costs)


def decide(obs, p, arm):
    cutoff = p["due"] - p["lead"]
    latest = cutoff - p["report_lag"]
    snapshot = latest if arm == "deadline_report" else 0
    prior_cost, quantity = _best_order(0.5, p)
    if cutoff < 0:
        return dict(purchase=None, order_time=None, quantity=0)
    purchase = None
    if 0 <= snapshot <= latest:
        # Under the symmetric observation law either potential signal has probability 1/2.
        conditional_cost = sum(_best_order(forecast(report, snapshot, p), p)[0]
                               for report in (0, 1)) / 2
        if conditional_cost + p["report_fee"] < prior_cost:
            purchase = snapshot
            response = obs["responses"][str(purchase)]
            if response["release"] <= cutoff:
                _, quantity = _best_order(forecast(response["report"], purchase, p), p)
    return dict(purchase=purchase, order_time=cutoff, quantity=quantity)


def score(world, decision, p):
    demand = p["high"] if world["regimes"][p["due"]] else p["low"]
    time = decision["order_time"]
    supplied = decision["quantity"] if time is not None and time + p["lead"] <= p["due"] else 0
    gap = demand - supplied
    fee = p["report_fee"] if decision["purchase"] is not None else 0
    loss = p["shortage_cost"] * max(0, gap) + p["holding_cost"] * max(0, -gap) + fee
    return dict(score=loss, recovery=abs(gap))
