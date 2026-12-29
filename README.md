# The value of demand reports and substitution in inventory control

[Read the paper](paper/gnn-domain-supply-chains.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Contribute](docs/HANDOFF.md) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-supply-chains/tree/main)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25581784](https://doi.org/10.5281/zenodo.25581784) · [Concept DOI 10.5281/zenodo.25247895](https://doi.org/10.5281/zenodo.25247895) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-supply-chains/tree/v2026.12.23) · [Zenodo record 25581784](https://zenodo.org/records/25581784) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.demand-reports-substitution-inventory-control) · [Exploratory analysis](exploratory/) · [Offline HTML](paper/gnn-domain-supply-chains.html)

For software citations, use the [GNN release index](https://github.com/ActiveInferenceInstitute/.github/blob/main/standards/gnn-releases.md) and the [core archive](https://doi.org/10.5281/zenodo.25306355). For an exact replay, follow the original engine revisions recorded with each result. The calendar date groups releases and does not override those pins.

## Report timing against the replenishment clock

Does buying a report at the latest actionable snapshot reduce stock imbalance?

The report snapshot shifts toward fulfillment while delivery still precedes the ordering cutoff. The score measures inventory and report cost per replenishment episode. Lower raw scores are better.

[Design](studies/primary/discussion.md) · [GNN model](studies/primary/model.gnn.md) · [Frozen operators](studies/primary/operators.py) · [Settings](settings/primary.json) · [Earlier results](evidence/primary.json) · [Validation results](evidence/validation-primary.json)

## Expiry and substitution in replenishment

Can stocking a flexible substitute reduce lost sales without increasing expiry costs?

A joint one-day stocking rule anticipates one-way substitution and consumes old stock first. The score measures lost-sales and waste cost per shop episode. Lower raw scores are better.

[Design](studies/second/discussion.md) · [GNN model](studies/second/model.gnn.md) · [Frozen operators](studies/second/operators.py) · [Settings](settings/second.json) · [Earlier results](evidence/second.json) · [Validation results](evidence/validation-second.json)

Both studies use paired synthetic worlds. Keep their units separate. The evaluator can use hidden states when scoring choices. A tied score can arise even when the actions differ.

[Research context](studies/synthesis.md) · [Formal assumptions](formal/README.md) · [Shared methods](https://github.com/ActiveInferenceInstitute/gnn-research) · [Independent checks](https://github.com/ActiveInferenceInstitute/gnn-benchmarks)

## Paired decision-time comparisons (2026-12-29)

Run the [decision-time runner](studies/decision_time.py) from the repository root with distinct development seeds from 10000 through 10063. Each seed generates one synthetic world shared by the baseline and proposal. Use `primary` or `second`.

```sh
python3.15 -m studies.decision_time primary 10001 10002
```

The [report policy](studies/primary/online.py) commits to a snapshot or declines before seeing any reply. Both arms have the same inclusive range of timely snapshots. The default rules consider the opening and latest snapshots respectively. At the order cutoff it receives only a purchased, timely report. An empty purchase window skips the offer, and an impossible order skips both calls. The [stocking policy](studies/second/online.py) receives the day and opening inventory. Demand and substitution affect the next opening through settlement after the order.

The JSON report (`gnn-decision-time-pairs/2026-12-29`) includes both arms’ decisions, scores and recovery values for each seed. Positive `gain` favors the proposal. Each entry in `steps` records the released observation, its SHA-256 `inputs` digest and the action. See the [examples guide](examples/README.md) for a custom policy and the [trace](examples/trace.py) of historical stress seed 60000.

The comparison and trace are unregistered diagnostics. They leave all registrations, draws and evidence unchanged. The frozen operators and JAX kernels use batch inputs that can expose unreleased values. Archived episode digests cannot establish what was available at each decision.

## Run the offline checks

Use Python 3.14 or 3.15, Git and a POSIX shell. Run the commands from the repository root. Only execute trusted local study components.

On macOS, CI runs the full reference suite and replays both frozen registered studies with Python 3.14 and 3.15. Some checks compare regenerated floating-point evidence byte for byte, which can depend on the platform math library. Ubuntu runs the policy and observation tests on Python 3.15.

```sh
export PYTHON=python3.15
sh run.sh quick
sh run.sh check
PYTHON=python3.14 sh run.sh check
```

## Compare the same sample across engines

Choose `primary` or `second` and specify the sample explicitly. The `historical` ledgers contain the original study runs. The `validation` ledgers use an independent generator and evaluator. The `registered` sample belongs to the subsequent public protocol. Run its full verification after the corresponding draw and evidence have been committed.

```sh
PYTHON=python3.15 sh run.sh round verify --all
sh run.sh inference primary --sample registered --backend reference
sh run.sh inference second --sample validation --backend reference
sh run.sh inference primary --sample historical --backend reference
```

For the optional native checks, keep the same study and sample. Use a configured CPU JAX environment with 64-bit precision. RxInfer requires Julia and its pinned project dependencies. Install them before an offline run.

```sh
PYTHON=/path/to/jax/bin/python sh run.sh inference primary --sample registered --backend jax
PYTHON=python3.15 sh run.sh inference primary --sample registered --backend rxinfer
```

Compare only estimates that share the same labels, observation rules and prior. The two settings within a sample reuse worlds. Compute the change within each matched world before estimating its uncertainty. These simulations require separate empirical validation.

## Replay the earlier studies

```sh
sh run.sh study plan second
sh run.sh study verify primary
sh run.sh validate --all --quick
sh run.sh full
```

The earlier paired studies each use 64 development worlds and 128 worlds in each of two evaluation settings. The [validation summary](evidence/validation-summary.json) covers 512 fresh labels per study under each setting. Preserve the old ledgers when comparing new implementations.

## Earlier controls and reproduction notes

[Study protocol](docs/generative.md) · [Shared methodology](vendor/gnn_research/METHODS.md) · [Claims](docs/claims.md) · [Build the paper](docs/manuscript/README.md) · [License](LICENSE)

The original controls retain their historical model names and file identifiers. The new study protocols use separate records. The [developer guide](docs/README.md) covers the original fixtures.

**Can local uncertainty amplify global shortages?**

Replay a four-stage distribution chain and compare the order variability, inventory cost, and service of base-stock, adaptive forecast, and belief-based policies.

[Methods](docs/methods.md) · [Domain model](models/four-stage.gnn.md) · [Developer guide](docs/README.md) · [Implementation handoff](docs/HANDOFF.md)

Run `python3 scripts/model_study.py` to [compare purchase calendars](evidence/model-study.json) on the same demand paths. Changing the report price only revalues existing purchases. Changing their frequency reruns the order, fulfillment and inventory process.

### Replay the simulation

```sh
sh run.sh
python3 experiment.py --config fixtures/small.json --seed 17 --output output/run-17.json
```

Use Python 3.14 or newer in the Git checkout. The default [fixture](fixtures/small.json) runs for 52 weeks, with two weeks of transport delay and a one-week information delay. Final demand rises from four to eight units at week 9. The public trace has desk-level views and decisions. The sibling `output/run-17.evaluator.json` has customer demand, shipments, fulfillment and scores. Supply `--without-reports` and a different output path to disable report purchases.

Run `python3 scripts/paper_data.py` to regenerate the [matched synthetic development pilot](evidence/pilot.json). The pilot compares ten common demand paths and reports immediate customer fill alongside order amplification and total cost. The results apply to this synthetic design.

### Replay the v1 control

```sh
python3 reference.py
```

The original passive filter reads its own [model](models/reference.gnn.md) and checks the associated parser record before emitting the [expected reference output](tests/expected.json). The offline test gate runs the starter control and domain checks together.

[Agent instructions](AGENTS.md) · [Citation](CITATION.cff) · [License](LICENSE)

### Follow-up analysis

At what price would the observed periodic report schedule break even?

Free reports still cost 147.5 extra credits per path, so mean break-even would require a subsidy of 4.47 credits per report. Immediate fulfillment fell by 6 units in total. Repricing holds the observed purchase decisions, report contents and inventory trajectories fixed.

Regenerate just this [analysis](evidence/robustness.json) with `sh run.sh robustness`. The [calculation](scripts/robustness.py) and [tests](tests/test_robustness.py) accompany the results. Run `sh run.sh evidence` for both the original pilot and the follow-up. Use `git diff --exit-code -- evidence` to check the regenerated records.

Reproduce the model comparison with `sh run.sh model`. Use `sh run.sh robustness` for sensitivity analysis. The [extension](evidence/extension.json), [integration checks](evidence/integration.json) and [assumption checks](evidence/domain-check.json) record different parts of the audit. Read the [public baseline and citation notes](docs/release.md) before interpreting them.
