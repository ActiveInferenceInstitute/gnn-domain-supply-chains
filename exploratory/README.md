# Exploratory sensitivity to a second assumption

This exercise reuses the 512 recorded labels for each study. We chose the alternative settings after the original analyses. These comparisons give no new independent replication or empirical validation. All parameters outside the two named controls remain at their registered stress values. Each row reports the average paired gain and its standard error. Positive gain favors the proposal. The interaction is the change in gain from the first row to the last under the alternative assumption minus the same change under the original assumption. We form both differences within each label before taking their mean and standard error.

Run from a trusted domain checkout with Python 3.14 or 3.15. Each command replays both contexts, compares the two original endpoint ledgers exactly and checks the complete exploratory output.

```sh
python3.15 -I -B exploratory/sensitivity.py . primary --check exploratory/primary.json
python3.15 -I -B exploratory/sensitivity.py . second --check exploratory/second.json
python3.15 -I -B exploratory/test_sensitivity.py
```

The diagnostic counts exact changes in generated state, released observation, the pair of complete policy outputs, the pair of scores and the oriented gain. A policy output may include probabilities, timing or an internal record alongside a physical decision. A matched label reuses the random stream, while a changed generator parameter can change which events consume it. The two contexts share labels, so subtracting marginal standard errors is invalid. The tables are descriptive. We made no correction for inspecting multiple cells.

## Study I

Does shorter lead time become valuable when demand regimes last longer?

The proposal `deadline_report` competes with `opening_report`. Gain is measured in inventory and report cost per replenishment episode. The two columns vary `persistence`.

| `lead` | Original 0.78, gain (SE) | Alternative 0.92, gain (SE) |
| --- | --- | --- |
| 5 | 0 (0) | 0 (0) |
| 4 | 0 (0) | 0 (0) |
| 3 | 0 (0) | -0.58984 (0.75621) |
| 2 | 0 (0) | 0.50391 (0.71229) |

The original endpoint change was 0 (0). The alternative change was 0.50391 (0.71229). Their paired interaction was **0.50391 (0.71229)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 0 | 512 | 512 | 0 | 0 | 0 |

Under stress, shorter lead times move the recorded order time without changing either score. With persistence 0.92, gains at lead times three and two have finite-law expectations of 0.36846 and 1.10531 cost units. The sampled three-period mean has the opposite sign. A noisy estimate can obscure the value of a purchasable report.

[Machine-readable grid](primary.json) · [Original protocol](../studies/primary/protocol.json) · [Source model](../studies/primary/operators.py) · [Independent generator and scoring](../studies/primary/validation.py)

## Study II

Does one extra inventory slot unlock a different substitution order?

The proposal `substitution_stock` competes with `separate_stock`. Gain is measured in lost-sales and waste cost per shop episode. The two columns vary `capacity`.

| `acceptance` | Original 7, gain (SE) | Alternative 8, gain (SE) |
| --- | --- | --- |
| 0.18 | 0 (0) | 0 (0) |
| 0.335 | 0 (0) | 0 (0) |
| 0.49 | 0 (0) | 0 (0) |
| 0.645 | 0 (0) | 0 (0) |
| 0.8 | 0 (0) | 0 (0) |

The original endpoint change was 0 (0). The alternative change was 0 (0). Their paired interaction was **0 (0)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 512 | 512 | 0 | 0 | 0 | 0 |

Demand realizations respond to acceptance, yet the policies always place the same orders. Enumeration found zero unequal reachable order states in all ten cells. Increasing capacity by one slot alone fails to create a difference under the stressed demand and waste assumptions. A follow-up should vary the waste charge and spike law jointly.

[Machine-readable grid](second.json) · [Original protocol](../studies/second/protocol.json) · [Source model](../studies/second/operators.py) · [Independent generator and scoring](../studies/second/validation.py)
