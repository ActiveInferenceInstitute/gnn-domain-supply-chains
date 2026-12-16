"""Reprice the recorded periodic report schedule against its masked control."""

import json
from pathlib import Path


def report_sensitivity(pilot):
    current_price = pilot["design"]["config"]["report_price"]
    if current_price <= 0:
        raise ValueError("recorded price must be positive to recover scored purchases")
    prices = sorted({0, current_price / 4, current_price / 2, current_price, current_price * 2})
    paths = {}
    for episode in pilot["episodes"]:
        seed = episode["seed"]
        available, disabled = (episode["conditions"][key] for key in ("belief", "belief_masked"))
        reports, control = available["scores"], disabled["scores"]
        if seed in paths or any(
            reports[key] != control[key] for key in ("evaluation_weeks", "customer_requested_units")
        ):
            raise ValueError("expected unique paths with matched demand and scoring windows")
        if disabled["purchased_reports"] or control["costs"]["reporting"]:
            raise ValueError("masked control contains report purchases")
        scored, remainder = divmod(reports["costs"]["reporting"], current_price)
        if remainder or not 0 < scored <= available["purchased_reports"]:
            raise ValueError("report charges do not recover a valid scored purchase count")
        for score in (reports, control):
            if score["total_cost"] != sum(score["costs"].values()):
                raise ValueError("recorded total cost differs from its components")
            if not 0 <= score["immediate_customer_units"] <= score["customer_requested_units"]:
                raise ValueError("immediate units fall outside demand")
        hold = reports["costs"]["holding"] - control["costs"]["holding"]
        backlog = reports["costs"]["backlog"] - control["costs"]["backlog"]
        paths[seed] = {
            "scoring_weeks": reports["evaluation_weeks"],
            "units_requested": reports["customer_requested_units"],
            "with_reports": {"costs": reports["costs"], "immediate_units": reports["immediate_customer_units"]},
            "without_reports": {"costs": control["costs"], "immediate_units": control["immediate_customer_units"]},
            "purchases_including_warmup": available["purchased_reports"],
            "scored_purchases": scored,
            "operating_cost_difference": hold + backlog,
            "immediate_units_difference": reports["immediate_customer_units"] - control["immediate_customer_units"],
            "break_even_price": -(hold + backlog) / scored,
        }
    expected = pilot["design"]["seeds"]
    if not paths or set(paths) != set(expected):
        raise ValueError("expected complete matched paths")
    total_operating = sum(row["operating_cost_difference"] for row in paths.values())
    total_purchases = sum(row["scored_purchases"] for row in paths.values())
    immediate = sum(row["immediate_units_difference"] for row in paths.values())
    rows = []
    for price in prices:
        differences = {
            seed: row["operating_cost_difference"] + price * row["scored_purchases"]
            for seed, row in paths.items()
        }
        rows.append({
            "price": price,
            "mean_cost_difference": sum(differences.values()) / len(paths),
            "less_costly_paths": sum(value < 0 for value in differences.values()),
            "equal_cost_paths": sum(value == 0 for value in differences.values()),
            "more_costly_paths": sum(value > 0 for value in differences.values()),
            "cost_differences_by_seed": differences,
        })
    break_even = -total_operating / total_purchases
    return {
        "question": "At what price would the observed periodic report schedule break even?",
        "finding": (f"Free reports still cost {rows[0]['mean_cost_difference']:.1f} extra credits "
                    f"per path, so mean break-even would require a subsidy of {-break_even:.2f} "
                    f"credits per report. Immediate fulfillment fell by {-immediate} units in total."),
        "limitation": "Repricing holds the observed purchase decisions, report contents and inventory trajectories fixed.",
        "panel": {
            "title": "Cost of repricing periodic reports",
            "unit": "Extra credits per path",
            "labels": [f"{row['price']:g} per report" for row in rows],
            "values": [row["mean_cost_difference"] for row in rows],
            "caption": "The observed reporting schedule costs more on average even at a zero report price.",
        },
        "inputs": {"recorded_price": current_price, "matched_paths": paths},
        "outputs": {
            "price_scenarios": rows,
            "scored_purchases": total_purchases,
            "total_operating_cost_difference": total_operating,
            "total_immediate_units_difference": immediate,
            "paths_with_lower_immediate_units": sum(row["immediate_units_difference"] < 0 for row in paths.values()),
            "paths_with_higher_immediate_units": sum(row["immediate_units_difference"] > 0 for row in paths.values()),
            "break_even_price": break_even,
        },
    }


def recompute() -> bytes:
    """Recompute the follow-up without changing the saved evidence."""
    path = Path(__file__).resolve().parents[1] / "evidence/pilot.json"
    pilot = json.loads(path.read_bytes())
    result = report_sensitivity(pilot)
    return (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


if __name__ == "__main__":
    target = Path(__file__).resolve().parents[1] / "evidence/robustness.json"
    target.write_bytes(recompute())
