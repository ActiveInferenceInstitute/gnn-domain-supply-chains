# Developer guide

[Project entry](../README.md) · [Replay API](api/index.md) · [Weekly event order and metrics](methods.md) · [Contribute](HANDOFF.md) · [Working agreement](../AGENTS.md)

Run the offline checks from the root with `PYTHON=python3.15 sh run.sh check` and `PYTHON=python3.14 sh run.sh check`. Git and a POSIX shell are required. The reference path works from this checkout alone. See [the paper](../paper/gnn-domain-supply-chains.pdf) and [the build guide](manuscript/README.md) for the separate rendering prerequisites. The [study descriptions](../studies/synthesis.md) explain the paired comparisons. Use `--sample` to select the dataset independently of the backend. The original control and its fixtures are documented below.

Verify the procedural GNN binding using `python3 experiment.py --check-model`. Generate the paired public and evaluator traces using `python3 experiment.py --config fixtures/small.json --seed 17 --output output/run-17.json`. The evaluator includes a hash of the public trace's content after removing execution metadata.

Run `python3 scripts/paper_data.py` to rebuild the [pilot record](../evidence/pilot.json). It retains realized demand paths, condition-level scores, summaries, and comparisons paired within each seed.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
