# Methods

## World and release clocks

A 36-week chain connects retailer, wholesaler, distributor and factory. Each starts with 12 shelf units, zero backlog and zero outstanding orders. Retail state $D_t$ follows a two-state Markov chain, started low before the first week, and retail arrivals are binomial draws with nine trials and probability 0.28 or 0.70 given the state. Development transition probabilities for entering or remaining high are 0.15 and 0.84. The held-out generator uses 0.24 and 0.78, lower capacity, and more frequent two-week transit. The filters keep the development law. Independent address-keyed draws fix potential capacity and transit by lane and week so that changes in past actions cannot advance an exogenous random stream.

Each week receipts enter stock first. Orders from the previous week enter the supply queue. Each desk fills the oldest requirement first up to stock and the week's lane capacity, and dispatch goes into one- or two-week transit. Customer sales leave the chain and external production enters it. The replenishment order is placed after fulfillment. A paid report requested at $t$ records whether customer demand at $t-2$ reached five units and becomes available at $t+1$. Only the retailer sees original demand. Each upstream desk sees its local orders and released reports. The binomial law provides report likelihood $L_z(D_s)$ at the recorded week $s$.

$$
b_s^+(d)=\frac{b_s^-(d)L_z(d)}{\sum_e b_s^-(e)L_z(e)},\qquad
b_t=b_s^+P^{\,t-s}.
$$ {#eq:supply-report-timestamp}

A downstream order affects the EWMA and can trigger a purchase. It never enters the retail report likelihood in [@eq:supply-report-timestamp]. Report availability fixes when the belief can change.

## Ledger and intervention

::: {#def:inventory-position .definition title="Inventory position"}
Shelf stock $S$ plus inbound commitments $C$ minus outbound backlog $B$ is the inventory position. Commitments partition into requests awaiting transmission, orders queued at the supplier, and physical goods in transit.
:::

Using [@def:inventory-position], if receipts are $R$, fill is $F$, new downstream requests are $D$, local orders are $Q$, and supplier-confirmed cancellations are $K$, the signed ledger increments by $Q-K-D$.

$$
(S+R-F)+(C-R+Q-K)-(B+D-F)=(S+C-B)+Q-K-D.
$$ {#eq:position-invariance}

::: {#prop:lead-time-orders .proposition title="Receipt and fulfillment invariance under fixed obligations"}
If initial positions, downstream request streams, cancellation streams and order-up-to targets agree, physical receipt and fulfillment timing cancel from the position recursion and orders agree by induction. A controller using receipt-dependent targets need not satisfy the premise.
:::

The Lean file proves [@eq:position-invariance] and commitment balance across the three disjoint ledger components. The simulation uses firm orders ($K=0$) and checks both per-stage commitment balances and global material conservation on every tick. Capacity and transit may change physical service at the same position.

## Policies and estimands

All rules cap replenishment at ten items per week. Base stock targets a position of 16. The bounded EWMA uses weight 0.28 with forecasts clipped to $[1,8]$, and targets four plus 2.65 times its local forecast. Upstream report policies blend 45% of that local forecast with 55% of the filtered retail mean before setting the target. The periodic arm buys every fourth eligible week. The adaptive arm buys when the high-state probability lies in $[0.27,0.73]$ and the new order departs from the previous EWMA by at least two units. Both policies cap purchases at eight per upstream desk and exclude reports that would arrive after the horizon.

$$
J=0.24\sum_{t,i} S_{ti}+2\sum_t B_{t,0}
 +0.65\sum_{t,i>0}B_{ti}+1.75\,N_{\mathrm{miss}}+N_{\mathrm{buy}}.
$$ {#eq:supply-service-credit}

Immediate misses count demand not filled in its request week. Recovery of demand state is measured by a Brier loss on upstream probabilities. We use 64 development worlds and 128 separately seeded held-out worlds, with one paired contrast per entire chain. Standard errors use the sample variation of the differences across chains.

## Earlier fixed-coverage purchase experiment

::: {#prop:equal-calendar-fees .proposition title="Equal fees across purchase phases"}
For phase $p$ in $\{0,1,2,3\}$, purchases occur in week $5+p+4b$ for block index $0\le b<12$. Each phase gives 12 distinct purchase weeks, all allowing delivery by week 53. The three upstream desks pay for 36 reports under every phase, so the observed difference in total cost between two paid phases equals the difference in their operating costs.
:::

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so a benefit is positive. Each label is reused across the mechanism and stress conditions. The unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:m5e24285ad9e2}

This estimator retains within-label dependence. Differences between settings can combine several changes to the world law. Sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation.
