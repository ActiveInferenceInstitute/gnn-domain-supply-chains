# Developer guide

[Project entry](../README.md) · [Weekly event order and metrics](methods.md) · [Handoff](HANDOFF.md) · [Working agreement](../AGENTS.md)

Test the offline path with `PYTHON=python3.12 sh run.sh` and `PYTHON=python3.13 sh run.sh`. The gate discovers the v1 controls and the domain tests. It uses the Python standard library and the local Git checkout.

Verify the procedural GNN binding using `python3 experiment.py --check-model`. Generate the paired public and evaluator traces using `python3 experiment.py --config fixtures/small.json --seed 17 --output output/run-17.json`. The evaluator includes a hash of the public trace's content after removing execution metadata.

Run `python3 scripts/paper_data.py` to rebuild the [pilot record](../evidence/pilot.json). It retains realized demand paths, condition-level scores, summaries, and comparisons paired within each seed.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
