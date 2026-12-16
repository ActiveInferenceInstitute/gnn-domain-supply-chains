"""Paired simulation of demand-report purchasing in a four-echelon chain."""

from collections import defaultdict
from math import comb

from gnn_research.probability import posterior
from gnn_research.runtime import released, rng


SPEC = {
    "question": "When does a timestamped retailer report justify its purchase in a stochastic supply chain?",
    "finding": "Paired service-adjusted supply cost under stochastic queues and delayed reporting",
    "limitation": "The stylized chain has one item and calibrated report emissions; credit weights are illustrative.",
    "unit": "simulation credits per chain",
    "baseline": "periodic",
    "proposal": "adaptive",
    "direction": "min",
    "development": "regular_resupply",
    "heldout": "volatile_resupply",
    "roles": {"regime": "HiddenState", "report": "Observation", "order": "Action", "purchase": "Action"},
    "parameters": {"horizon": 36, "report_fee": 1.0, "review_interval": 4, "report_age": 2, "ewma_weight": 0.28},
}

PERIODS = SPEC["parameters"]["horizon"]
FEE = SPEC["parameters"]["report_fee"]
REVIEW = SPEC["parameters"]["review_interval"]
REPORT_AGE = SPEC["parameters"]["report_age"]
ALPHA = SPEC["parameters"]["ewma_weight"]
DEMAND_PROB = (0.28, 0.70)
POLICIES = ("base_stock", "ewma", "periodic", "adaptive")
SCENARIOS = {
    "regular_resupply": (0.15, 0.84, 0.82, 0.76),
    "volatile_resupply": (0.24, 0.78, 0.63, 0.47),
}
REPORT_HIGH = tuple(sum(comb(9, k) * p**k * (1 - p)**(9 - k) for k in range(5, 10))
                    for p in DEMAND_PROB)


def position(stock, outstanding, backlog):
    return stock + outstanding - backlog


def transition(p_high, low_to_high, high_to_high):
    return low_to_high * (1 - p_high) + high_to_high * p_high


def lag_update(p_high, likelihood, age, low_to_high, high_to_high):
    p_high = posterior((1 - p_high, p_high), likelihood)[1]
    for _ in range(age):
        p_high = transition(p_high, low_to_high, high_to_high)
    return p_high


def make_world(seed, scenario):
    p01, p11, capacity, fast = SCENARIOS[scenario]
    states = []
    demand = []
    speed = []
    limits = []
    high = False
    for t in range(PERIODS):
        high = rng(seed, "demand-regime", t).random() < (p11 if high else p01)
        states.append(int(high))
        draws = rng(seed, "customer-demand", t)
        demand.append(sum(draws.random() < DEMAND_PROB[high] for _ in range(9)))
        limits.append(tuple(5 + 4 * (rng(seed, "lane-capacity", t, i).random() < capacity)
                            for i in range(5)))
        speed.append(tuple(1 + (rng(seed, "lane-transit", t, i).random() >= fast)
                           for i in range(4)))
    return {"regime": states, "demand": demand, "capacity": limits, "transit": speed}


def buy_report(rule, t, spent, p_high, downstream_order, outline):
    if t < REPORT_AGE or t + 1 >= PERIODS or spent >= 8:
        return False
    if rule == "periodic":
        return (t - REPORT_AGE) % REVIEW == 0
    if rule == "adaptive":
        innovation = abs(downstream_order - outline)
        return 0.27 <= p_high <= 0.73 and innovation >= 2.0
    return False


def order_quantity(rule, station, local_forecast, belief, inv_position):
    target = 16 if rule == "base_stock" else 4 + 2.65 * local_forecast
    if station and rule in ("periodic", "adaptive"):
        retailer_forecast = 9 * (DEMAND_PROB[0] + belief * (DEMAND_PROB[1] - DEMAND_PROB[0]))
        target = 4 + 2.65 * (0.45 * local_forecast + 0.55 * retailer_forecast)
    return min(10, max(0, round(target - inv_position)))


def advance_filter(latest_p, latest_time, report, now, p01, p11):
    if report is not None:
        stamp = report["generated_at"]
        for _ in range(stamp - latest_time):
            latest_p = transition(latest_p, p01, p11)
        likelihood = REPORT_HIGH if report["high"] else tuple(1 - x for x in REPORT_HIGH)
        latest_p = lag_update(latest_p, likelihood, 0, p01, p11)
        latest_time = stamp
    present_p = latest_p
    for _ in range(now - latest_time):
        present_p = transition(present_p, p01, p11)
    return latest_p, latest_time, present_p


def run_policy(exogenous, rule):
    p01, p11, _, _ = SCENARIOS[SPEC["development"]]
    stock = [12] * 4
    backlog = [0] * 4
    outstanding = [0] * 4
    ewma = [4.0] * 4
    shipments = defaultdict(lambda: [0] * 4)
    requests = defaultdict(lambda: [0] * 4)
    purchased = [0] * 4
    inbox = [[] for _ in range(4)]
    latest = [(0.0, -1) for _ in range(4)]
    supplier_backlog = produced = served = immediate = 0
    holding_cost = backlog_cost = brier = 0.0
    public = []
    for t, demand in enumerate(exogenous["demand"]):
        for i, due in enumerate(shipments.pop(t, [0] * 4)):
            stock[i] += due
            outstanding[i] -= due
        local_orders = requests.pop(t, [0] * 4)
        supplier_backlog += local_orders[0]
        local_orders = [demand, *local_orders[1:]]
        limits = exogenous["capacity"][t]
        durations = exogenous["transit"][t]
        leaving = min(limits[4], supplier_backlog)
        supplier_backlog -= leaving
        shipments[t + durations[3]][3] += leaving
        produced += leaving
        orders = [0] * 4
        high_forecasts = []
        accessed = []
        purchases = []
        public_view = []
        for i in range(4):
            waiting = backlog[i]
            backlog[i] += local_orders[i]
            fill = min(stock[i], limits[i], backlog[i])
            backlog[i] -= fill
            stock[i] -= fill
            if i == 0:
                served += fill
                immediate += max(0, fill - waiting)
            else:
                shipments[t + durations[i - 1]][i - 1] += fill
            reports = released(inbox[i], t)
            inbox[i] = [r for r in inbox[i] if r["available_at"] > t]
            report = reports[0] if reports else None
            old_p, stamp = latest[i]
            old_p, stamp, p_high = advance_filter(old_p, stamp, report, t, p01, p11)
            latest[i] = old_p, stamp
            previous_forecast = ewma[i]
            ewma[i] = min(8.0, max(1.0, (1 - ALPHA) * ewma[i] + ALPHA * local_orders[i]))
            inv_position = position(stock[i], outstanding[i], backlog[i])
            orders[i] = order_quantity(rule, i, ewma[i], p_high, inv_position)
            outstanding[i] += orders[i]
            if i == 3:
                requests[t + 1][0] = orders[i]
            else:
                requests[t + 1][i + 1] = orders[i]
            if i:
                high_forecasts.append(p_high)
                brier += (p_high - exogenous["regime"][t])**2
                if report is not None:
                    accessed.append([i, report])
                public_view.append([local_orders[i], stock[i], backlog[i], inv_position])
                if buy_report(rule, t, purchased[i], p_high, local_orders[i], previous_forecast):
                    purchased[i] += 1
                    purchases.append(i)
                    generated = t - REPORT_AGE
                    inbox[i].append({"generated_at": generated, "available_at": t + 1,
                                     "high": exogenous["demand"][generated] >= 5})
        transport = [sum(batch[i] for batch in shipments.values()) for i in range(4)]
        newly_placed = [orders[i] for i in range(4)]
        promised = [backlog[1] + transport[0], backlog[2] + transport[1],
                    backlog[3] + transport[2], supplier_backlog + transport[3]]
        assert all(outstanding[i] == promised[i] + newly_placed[i] for i in range(4))
        assert sum(stock) + sum(transport) + served == 48 + produced
        holding_cost += 0.24 * sum(stock)
        backlog_cost += 2.0 * backlog[0] + 0.65 * sum(backlog[1:])
        public.append({"t": t, "desk": public_view, "orders": orders[1:], "p_high": high_forecasts,
                       "reports": accessed, "purchases": purchases})
    missed = sum(exogenous["demand"]) - immediate
    cost = holding_cost + backlog_cost + 1.75 * missed + FEE * sum(purchased)
    return cost, brier / (3 * PERIODS), public, {
        "served_immediately": immediate, "served_eventually": served, "produced": produced,
        "purchases": sum(purchased), "holding_cost": holding_cost, "backlog_cost": backlog_cost,
        "immediate_misses": missed, "final_backlog": backlog[0], "physical_balance": sum(stock) + sum(transport),
    }


def world(seed, scenario):
    exogenous = make_world(seed, scenario)
    runs = {rule: run_policy(exogenous, rule) for rule in POLICIES}
    return {
        "scores": {rule: run[0] for rule, run in runs.items()},
        "recovery": {rule: run[1] for rule, run in runs.items()},
        "public": {rule: run[2] for rule, run in runs.items()},
        "truth": {**exogenous, "outcomes": {rule: run[3] for rule, run in runs.items()}},
    }


def microcase():
    return {
        "receipt_position": position(8 + 4, 7 - 4, 3),
        "lagged_high": lag_update(0.5, (0.25, 0.75), 1, 0.2, 0.8),
    }
