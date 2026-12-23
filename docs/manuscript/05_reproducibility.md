# Reproducibility and provenance

## Environment and commands

Use Python 3.15 or 3.14, Git and a POSIX shell from the repository root. The checks, evidence regeneration and manuscript build are:

```sh
export PYTHON=python3.15
sh run.sh check
sh run.sh quick
PYTHON=python3.14 sh run.sh check
sh run.sh evidence
sh run.sh full
```

`sh run.sh check` runs the test suite and the standalone reference check. `sh run.sh quick` verifies receipt integrity and replays one world from each split of the generative study. `sh run.sh evidence` recomputes the retained evidence records and checks them against the committed files; running it must leave `evidence/` and `data/` unchanged (`git diff --exit-code -- evidence data`). The rendering build additionally requires the pinned Template checkout and Pandoc, pandoc-crossref, Poppler and TeX Live:

```sh
export TEMPLATE_ROOT="/absolute/path/to/dedicated/template"
test "$(git -C "$TEMPLATE_ROOT" rev-parse 'HEAD^{tree}')" = "30248e8722ff73227b3c090829a57e913ef517f6"
sh run.sh paper
```

`sh run.sh paper` runs `scripts/render.sh`, which regenerates figures with the renderer environment (`scripts/illustrate.py`), registers inputs (`scripts/register.py`), checks equation numbering (`scripts/number_equations.py --check`), renders the PDF and self-contained HTML through the pinned Template pipeline, validates the output, and writes `output/offline.html` and `output/reports/offline-edition.json` with `scripts/offline.py`. The repository copies are `paper/gnn-domain-supply-chains.pdf`, `paper/gnn-domain-supply-chains.html` and `paper/receipt.json`.

## Evidence map

[@tbl:evidence] maps the principal manuscript claims and figures to their committed evidence records, generators and analyses. All numbers in prose, captions, alt text, tables and figure pixels are read from or traceable to these records; no measured value is edited in the manuscript.

| Claim or display | Evidence record | Generator or analysis |
|:---|:---|:---|
| Four-stage pilot plates [@fig:panel1]–[@fig:panel4] | `evidence/pilot.json` | `scripts/paper_data.py`; 10 matched paths, 52 weeks, 4 warm-up and 48 scored weeks |
| Periodic-report repricing [@fig:panel5] | `evidence/robustness.json` | `scripts/robustness.py`; recomputation test `scripts/robustness.py::recompute` |
| Report cost under shipment delays [@fig:panel6] | `evidence/extension.json` | `scripts/extension.py`; 32 paired demand paths |
| Stochastic four-stage chain [@fig:panel7] | `evidence/generative.json`; `evidence/evaluator.jsonl`; `evidence/trials.jsonl` | `scripts/generative.py`; 64 development and 128 held-out worlds |
| Original linked studies | `evidence/primary.json`; `evidence/second.json`; `evidence/diagnostics-second.json`; `evidence/inference.json` | `studies/primary/`, `studies/second/`; 64 development and 128 mechanism/stress worlds per study |
| Worked receipt and posterior microcase [@ex:ledger-microcase] | `evidence/generative.json` (`microcase`) | `scripts/generative.py`; receipt position 12 and lagged high-state probability 0.65 |
| Independent validation | `evidence/validation-primary.json`; `evidence/validation-second.json`; `evidence/validation-summary.json` | `sh run.sh validate --all`; 512 fresh worlds per study and setting |
| Prospective replication [@fig:paired] | `evidence/public-primary.json`; `evidence/public-second.json`; `evidence/public-summary.json` | `sh run.sh round verify --all`; 512 shared labels per study |
| Exploratory sensitivity and margins [@fig:sensitivity] | `exploratory/primary.json`; `exploratory/second.json`; `exploratory/margins.json` | `exploratory/sensitivity.py`; post hoc, reused public labels |
| Equal-count purchase phases [@tbl:phase] | `evidence/domain-check.json` | `scripts/domain_check.py`; 24 paired paths; Lean `formal/Domain.lean` |
| Report-market pricing | `evidence/report-market.json` | `scripts/report_market.py`; Lean `formal/ReportMarket.lean` and `formal/PaidRead.lean` |
| Optional sensing | `evidence/acquisition.json` | `scripts/acquisition.py`; exact enumeration of 6 plans |
| GNN binding and ontology roles | `evidence/integration.json`; `evidence/acquisition.json`; `models/v2.gnn.md` | `scripts/integration.py`; `scripts/acquisition.py` |
| Formal obligations | `formal/obligations.json`; `formal/integrated-obligations.json` | Lean modules in `formal/`; conditional statements, not simulator certification |
: Evidence map for claims, displays and analyses. Each generated figure is registered in `docs/manuscript/figures/figure_registry.json` with a stable label, caption, generator and alt text. {#tbl:evidence}

`sh run.sh model` reproduces the model comparison and acquisition records; `sh run.sh robustness` reproduces the repricing follow-up. The study protocols and random draw records are in `studies/primary/` and `studies/second/`; the earlier 52-week fixture and its controls are documented in `docs/methods.md` and `docs/release.md`. The original fixtures, ledgers and protocols are retained separately from the linked studies and must not be pooled with them.

## Formal and computational scope

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive] and finite-law routines [@fepsoftware] are authenticated locally. The round-trip check binds the numerical settings and declared roles in `models/v2.gnn.md` to the experiment. A valid graph can still omit a causal dependency. Lean modules in `formal/` state the assumptions of the mathematical results: `Domain.lean` proves the calendar, fee and inventory-position identities; `Paired.lean` checks the actionable-snapshot equivalence and substitution unit balance; `PaidRead.lean` and `ReportMarket.lean` cover last-reading rules and experiment pricing; `Integrated.lean` proves the accuracy threshold in [@prop:unit-report-fee] and the waste-cost balance in [@prop:waste-tradeoff]. Simulation accuracy, implementation fidelity and correspondence with observations require separate checks, and the Lean module states conditional statements only.

The report-market and recovery calculations in `formal/`, `scripts/` and `exploratory/` separate calculations on recorded scores from conditional statements proved in Lean. `formal/obligations.json` indexes the mathematical obligations and their assumptions; `formal/integrated-obligations.json` binds each integrated decision claim to its model, parameters, intervention, evaluator and policy code. The study graph leaves the Outcome role undeclared in the ontology bridge; the bridge resolves hidden state, observation and action roles, and the executable evaluator defines the scoring output independently.

## Replaying the paired and prospective studies

For the original paired studies, run `sh run.sh full`, then `sh run.sh inference primary --sample historical` and repeat with `second`. The timing tests check which paid reports can reach the order cutoff. See `evidence/inference.json` for predictive probabilities and paired shifts, `formal/Paired.lean` for the conditional identities, and the comparison records for JAX [@jaxteam] and RxInfer [@bagaev2023] checks. The predictive probabilities for the original validation and prospective labels are recomputed by the same factor-graph implementation; a conditional rate with no decisive outcomes retains its prior.

For the independent comparison, run `sh run.sh validate --all`. Use `sh run.sh study primary --backend jax` for a batched policy replay or `sh run.sh inference second --sample validation --backend rxinfer` for a fresh factor-graph fit. The two validation ledgers and development diagnostics are stored separately from the original records. The public prospective protocol is fixed by the registration commit documented in `docs/registration.md` and identified in the repository history (`13619cf92b11042439da862f84ee8a174b370926`); run `sh run.sh round verify --all` to regenerate the public paired ledgers and select `--sample registered` for posterior inference. A separate JAX replay checks actions against the reference policy, and RxInfer fits the decisive and conditional rates for each setting. Results include ties and adverse comparisons.

## Public source, metadata and AI assistance

The public repository is [the GNN domain supply-chains project](https://github.com/ActiveInferenceInstitute/gnn-domain-supply-chains), with the versioned source at `v2026.12.23`. The paper uses simulated observations only. The original controls, independent validation and prospective replication have different draw records and are analyzed separately; the exploratory directory records post hoc analyses and supplies no independent replication. The DOI on the cover and in `docs/manuscript/config.yaml` identifies this preprint, `10.5281/zenodo.25247896`. The public repository retains a dated copy of the original reservation (`docs/manuscript/reservation.json`); that reservation preserves the earlier title and is not a claim of journal publication. The release metadata are in `publication.json` and `CITATION.cff`; the claim trace is in `docs/claims.md`.

Daniel Ari Friedman is the named author. Codex and Sol assisted with code, numerical analysis, formalization, literature review, figures and writing. This is a preprint: the computational checks, formal proofs and paired simulations do not constitute independent peer review or empirical validation.
