# Compare two policies

From the repository root, run Python 3.14 or 3.15 with one or more distinct development seeds (10000–10063).

```sh
python3.15 -m studies.decision_time primary 10001 10002
python3.15 -m studies.decision_time second 10001 10002
```

The [runner](../studies/decision_time.py) generates one world per seed. In the `gnn-decision-time-pairs/2026-12-29` report, each row in `rows` has a `seed` and two `arms`. Each arm contains the full `decision`, `score`, `recovery` and ordered `steps`. The `changed` flag compares complete decisions, so a tie can still have different actions. Both studies minimize cost. Each `gain` is baseline score minus proposal score, and `mean_gain` averages these within-world differences.

## Try a local policy

Replace the primary proposal with a policy that declines the report and orders the low quantity.

```python
from studies.decision_time import compare


class SkipReport:
    def __call__(self, view, settings, arm):
        if view["stage"] == "purchase":
            return None
        return settings["low"]


report = compare("primary", [10001, 10002], proposal_factory=SkipReport)
print(report["mean_gain"], report["unit"])
```

Use `baseline_factory` or `proposal_factory` to replace either rule. The arm names identify the two roles and `custom_arms` lists replacements. For a single arm on your own world use `run(key, world, p, arm, policy_factory=SkipReport)` from the same module.

At the purchase step, both arms see the same `earliest`, `latest` and `cutoff`. Return an integer snapshot in that inclusive window or `None`. Only the selected reply becomes visible at the order step.

A zero-argument factory creates a fresh callable for each seed, arm and condition. Keep state on that instance across its decisions. The runner rejects reuse of a callable or a bound method’s owner within a run. The rule receives a detached observation, the public `POLICY_PARAMETERS` settings and its arm name. Use trusted local code. Python globals, shared closures and other external state can bypass argument isolation.

## Inspect historical stress seed 60000

```sh
python3.15 examples/trace.py primary
python3.15 examples/trace.py second
```

The [trace](trace.py) replays one historical stress world through the same step interface. Its `gnn-decision-time/2026-12-29` JSON has `sample` set to `historical`, `phase` set to `stress` and both `arms` at the top level. The purchase step precedes any report. The order step can include a timely purchased report. The stocking study releases only the day and opening inventory.

In either output, each step contains the actual `observation`, its `inputs` digest and the raw `action`. Recompute a digest with `sha(encode(step["observation"]))` from `vendor.gnn_execute.study`. The historical ledger hashes a whole episode and complete decisions. Its hashes are unsuitable for checking these per-step inputs.

Both outputs have `registered` set to `false`. They create no draw and leave the historical and registered protocols and evidence unchanged. Use `PYTHON=python3.15 sh run.sh study verify primary` (or `second`) for the frozen historical ledger and `PYTHON=python3.15 sh run.sh round verify --all` for both registered studies. These replay commands use the original batch interfaces.
