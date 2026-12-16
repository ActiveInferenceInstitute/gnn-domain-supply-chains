# Reproduction and interpretation

## Held-out comparison

The preassigned contrast in [@fig:panel7] subtracts the mean for `periodic` from the mean for `adaptive` within matched worlds. The endpoints measure simulation credits per chain. The ordered ledgers retain ties and the scores of the alternative policies. Apparent differences across the opening figures and this comparison may reflect different environments or different outcome definitions.

![Mean simulation credits per chain across the held-out worlds. Lower values are preferred. The first two rows form the paired comparison.](figures/panel-7.png){#fig:panel7 width=94% fig-alt="simulation credits per chain. periodic 1049.1, adaptive 1042.1, base stock 503.02, ewma 1195.1."}

## Evidence and proof scope

Use Python 3.14 or 3.15 from the repository root. Run `sh run.sh quick` for receipt integrity and two world replays. Run `sh run.sh evidence` to evaluate both environments and the earlier controls. The independent examples and proposed field checks are documented in `docs/generative.md`. The paired contrasts and their denominators are stored in `evidence/generative.json`. Join the two trial files on phase and seed. Each scenario defines a controlled population. The results cannot estimate variability across choices of simulator.

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive] and finite-law routines [@fepsoftware] are authenticated locally. The round-trip check binds the numerical settings and declared roles in `models/v2.gnn.md` to the experiment. A valid graph can still omit a causal dependency. The Lean module `formal/Domain.lean` states the assumptions of the mathematical results. Its proofs cover the stated identities and implications. Simulation accuracy, implementation fidelity and correspondence with observations require separate checks.

The separate comparison of experiments [@blackwell1953] prices a degraded report for logarithmic prediction. Its units are nats. Policy rankings under other losses require their own evaluation. The companion guide gives the derivations and the separate proofs. The implementation of each control remains in this repository. A local rendering environment and the separate proof environment are required only for those additional checks.

## Replaying the paired studies

Run `sh run.sh full`, then `sh run.sh inference primary --sample historical` and repeat with `second`. The timing tests check which paid reports can reach the order cutoff. See `evidence/inference.json` for predictive probabilities and paired shifts, `formal/Paired.lean` for the conditional identities, and the companion for JAX and RxInfer checks.

## Reproducing the independent comparison

Run the two independent experiments with `sh run.sh validate --all`. Use `sh run.sh study primary --backend jax` for a batched policy replay or `sh run.sh inference second --sample validation --backend rxinfer` for a fresh factor-graph fit. The study folders contain the protocol and random draw. The two validation ledgers and development diagnostics are stored separately. Mathematical obligations and their assumptions are indexed in `formal/obligations.json`.

The additional Lean checks address latest snapshot, inventory partition and waste contrast. The ontology bridge resolves the hidden state, observation and action roles. Outcome denotes the evaluator output in the executable study graph. The ontology bridge leaves that role undeclared.

## Public protocol and evidence

Access the [public repository](https://github.com/ActiveInferenceInstitute/gnn-domain-supply-chains). The paper uses simulated observations. The original controls, independent validation and prospective replication have different draw records and must be analyzed separately. Results include ties and adverse comparisons. The DOI on the cover is reserved.

The [registration commit](https://github.com/ActiveInferenceInstitute/gnn-domain-supply-chains/tree/13619cf92b11042439da862f84ee8a174b370926) fixes both protocols. Run `sh run.sh round verify --all` to regenerate the public paired ledgers. Select `--sample registered` for posterior inference. A separate JAX replay checks actions against the reference policy. RxInfer fits the decisive and conditional rates for each setting. A conditional rate with no decisive outcomes retains its prior.

## AI assistance and review status

Daniel Ari Friedman is the proposed author. Codex and Sol assisted with code, analysis, figures and writing. This public working draft awaits author and subject review.
