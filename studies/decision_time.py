"""Compare trusted local policies on paired synthetic development worlds."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from statistics import mean

from vendor.gnn_execute.study import admit, allocation, encode, numeric, sha

ROOT = Path(__file__).resolve().parents[1]


def run(key, world, p, arm, *, policy_factory=None):
    """Play one arm on a supplied world and record each decision-time input.

    A zero-argument factory must return a fresh rule(view, settings, arm) for
    each condition. The rule keeps its own state across that condition's steps.
    """
    return _play(key, world, p, arm, policy_factory, {})


def _play(key, world, p, arm, factory, instances):
    if key == "primary":
        from .primary import online, operators
    elif key == "second":
        from .second import online, operators
    else:
        raise ValueError("unknown study")
    if arm not in (operators.SPEC["baseline"], operators.SPEC["proposal"]):
        raise ValueError("unknown arm")

    # Hidden interventions and generator parameters stay with the simulator.
    settings = {name: p[name] for name in online.POLICY_PARAMETERS}
    if not all(numeric(value) for value in settings.values()):
        raise ValueError("invalid study parameter")
    rules = {}
    steps = []

    def choose(view, *, condition=None):
        if condition not in rules:
            rule = online.decide
            if factory is not None:
                rule = factory()
                # Retrieving a bound method creates a new wrapper around the same owner.
                # Retain owners across the comparison so IDs cannot be recycled.
                owner = getattr(rule, "__self__", rule)
                if not callable(rule) or id(owner) in instances:
                    raise ValueError("policy factory must return a fresh callable")
                instances[id(owner)] = owner
            rules[condition] = rule
        inputs = sha(encode(view))
        action = deepcopy(rules[condition](deepcopy(view), settings.copy(), arm))
        step = dict(observation=view, inputs=inputs, action=action)
        if condition is not None:
            step["condition"] = condition  # Receipt metadata, never a policy input.
        steps.append(step)
        return action

    decision = online.play(world, p, arm, choose)
    return dict(decision=decision, steps=steps)


def _paired(key, phase, seeds, baseline_factory=None, proposal_factory=None):
    plan, op = admit(ROOT, key)
    p = plan["parameters"] | plan["settings"][phase]
    baseline, proposal = op.SPEC["baseline"], op.SPEC["proposal"]
    factories = {baseline: baseline_factory, proposal: proposal_factory}
    sign = 1 if op.SPEC["direction"] == "max" else -1
    instances = {}
    rows = []
    for seed in seeds:
        world = op.generate(seed, p)
        arms = {}
        for arm, factory in factories.items():
            result = _play(key, world, p, arm, factory, instances)
            scores = op.score(world, result["decision"], p)
            if set(scores) != {"score", "recovery"} or not all(map(numeric, scores.values())):
                raise ValueError("invalid endpoint")
            arms[arm] = result | scores
        a, b = arms[baseline], arms[proposal]
        rows.append(
            dict(
                seed=seed,
                arms=arms,
                changed=a["decision"] != b["decision"],
                gain=sign * (b["score"] - a["score"]),
            )
        )
    metadata = dict(
        study=plan["binding"]["id"],
        registered=False,
        phase=phase,
        baseline=baseline,
        proposal=proposal,
        custom_arms=[arm for arm, factory in factories.items() if factory is not None],
        direction=op.SPEC["direction"],
        unit=op.SPEC["unit"],
    )
    return metadata, rows


def compare(key, seeds, *, baseline_factory=None, proposal_factory=None):
    """Compare both arms on the same development worlds. Positive gain favors the proposal."""
    seeds = list(seeds)
    allowed = allocation("development")
    if not seeds or any(type(seed) is not int or seed not in allowed for seed in seeds):
        raise ValueError("choose development seeds from 10000 through 10063")
    if len(set(seeds)) != len(seeds):
        raise ValueError("duplicate development seed")
    metadata, rows = _paired(key, "development", seeds, baseline_factory, proposal_factory)
    return dict(
        schema="gnn-decision-time-pairs/2026-12-29",
        **metadata,
        rows=rows,
        mean_gain=mean(row["gain"] for row in rows),
    )


def historical_trace(key):
    """Replay one historical stress world through the unregistered step interface."""
    metadata, (row,) = _paired(key, "stress", [60000])
    return dict(schema="gnn-decision-time/2026-12-29", sample="historical", **metadata, **row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=("primary", "second"))
    parser.add_argument(
        "seeds", nargs="+", type=int, help="distinct development seeds (10000–10063)"
    )
    args = parser.parse_args()
    try:
        result = compare(args.study, args.seeds)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, allow_nan=False))
