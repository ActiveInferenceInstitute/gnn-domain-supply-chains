# Results

## Stochastic chain

Adaptive buying lowers mean cost from 871.44 to 863.99 in development and from 1049.11 to 1042.12 on held-out chains. The paired adaptive-minus-periodic effects are −7.45 credits (standard error 3.43) and −6.99 credits (standard error 2.82), respectively. Both rules average exactly 24 purchases per chain in both sets. On held-out chains they fill 76.85 and 76.90 customer items immediately, respectively. The contrast therefore measures rearranging purchases under this high-utilization budget, with a small change in average service.

Base stock averages 503.02 credits and 108.27 immediate units on held-out chains. EWMA averages 1195.09 credits and 69.68 immediate units. Thus the adaptive report timing improves the matched reporting rule while the simpler control yields the best service and cost in this fixture. The held-out high-state Brier losses are 0.25227 for periodic and 0.24979 for adaptive reporting, a paired difference of −0.00248 (standard error 0.00149). Selective reporting is only one component of the replenishment decision.

The receipt microcase starts at position $8+7-3=12$. Four receipts leave $12+3-3=12$. A separate observed-state microcase reweights a fair prior by high and low likelihoods 0.75 and 0.25, then predicts the current week after one transition to yield a high-state probability of 0.65.

## Earlier controls

The original deterministic and matched demand fixtures provide controls for amplification and inventory-position effects. In that earlier study, free reports still added a mean 147.5 credits under the observed purchase schedule. The next figure uses the same recorded decisions at several prices.


![The observed reporting schedule costs more on average even at a zero report price.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="Extra credits per path. 0 per report 147.5, 0.5 per report 164, 1 per report 180.5, 2 per report 213.5, 4 per report 279.5."}

When target coverage and message clocks were fixed, varying the physical lead time changed fill and costs while preserving orders in the earlier fixture, as predicted by [@prop:lead-time-orders]. The stochastic chain adds separate capacity and demand shocks to this baseline.


![Mean report-access minus masked-report cost at fixed target coverage. Each difference pairs identical customer demand. Positive values favor masking.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="simulation credits per path. 1 wk 171.53, 2 wk 218.03, 3 wk 242.06, 4 wk 231.66."}
