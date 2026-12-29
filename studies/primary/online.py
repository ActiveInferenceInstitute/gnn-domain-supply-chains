"""Commit to one purchase before receiving any demand information."""

from .operators import _best_order, forecast

POLICY_PARAMETERS = (
    "due",
    "lead",
    "report_lag",
    "persistence",
    "accuracy",
    "low",
    "high",
    "shortage_cost",
    "holding_cost",
    "report_fee",
)


def decide(view, p, arm):
    if view["stage"] == "purchase":
        snapshot = view["latest"] if arm == "deadline_report" else view["earliest"]
        # Evaluate the two possible replies before the real one is released.
        expected = sum(_best_order(forecast(report, snapshot, p), p)[0] for report in (0, 1)) / 2
        if expected + p["report_fee"] < _best_order(0.5, p)[0]:
            return snapshot
        return None

    probability = 0.5
    if "report" in view:
        probability = forecast(view["report"], view["purchase"], p)
    return _best_order(probability, p)[1]


def play(world, p, arm, choose):
    if any(type(p[key]) is not int or p[key] < 0 for key in ("due", "lead", "report_lag")):
        raise ValueError("invalid delivery calendar")
    cutoff = p["due"] - p["lead"]
    if cutoff < 0:
        return dict(purchase=None, order_time=None, quantity=0)

    latest = cutoff - p["report_lag"]
    purchase = None
    if latest >= 0:
        # Both policies may purchase any integer snapshot in this inclusive window.
        purchase = choose(dict(stage="purchase", earliest=0, latest=latest, cutoff=cutoff))
        if purchase is not None and (type(purchase) is not int or not 0 <= purchase <= latest):
            raise ValueError("purchase outside the actionable snapshot window")

    # The order call occurs at the cutoff. Only an accepted purchase can open a reply.
    order = dict(stage="order", cutoff=cutoff, purchase=purchase)
    if purchase is not None:
        release = purchase + p["report_lag"]
        if not purchase <= release <= cutoff:
            raise ValueError("report outside the delivery window")
        order.update(release=release, report=world["signals"][purchase])
    quantity = choose(order)
    if type(quantity) is not int or quantity not in (p["low"], p["high"]):
        raise ValueError("invalid order quantity")
    return dict(purchase=purchase, order_time=cutoff, quantity=quantity)
