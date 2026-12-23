# Methods

The paper reports two linked inventory studies, together with an earlier four-stage delayed chain and a set of accounting and pricing controls. The two linked studies share a paired design discipline but differ in observation process, score, recovery endpoint and generator. [@fig:design] shows how development, historical settings, independent validation, prospective replication and exploratory sensitivity analyses fit together.

![Evidence architecture of the two linked paired studies. The development and historical phase has 64 development worlds per study plus 128 mechanism and 128 stress worlds; independent validation adds 512 fresh worlds per study and setting; the preregistered replication uses 512 shared labels per study across mechanism, stress and restored settings; exploratory grids use 512 labels in 8 (Study I) and 10 (Study II) cells. Earlier four-stage controls cover 10 matched pilot paths and 24 equal-count phase paths.](figures/design.png){#fig:design width=96% fig-alt="Five-column schematic of the evidence architecture. Column 1 development and controls: 64 development worlds per study, 128 mechanism and 128 stress historical worlds, 10 four-stage pilot paths and 24 equal-count phase paths. Column 2 historical paired settings with mechanism and stress parameters. Column 3 independent validation on 512 fresh worlds per study and setting. Column 4 prospective replication on 512 shared labels per study across mechanism, stress and restored settings. Column 5 exploratory grids on 512 labels per cell, 8 cells for Study I and 10 for Study II, plus omission margins."}

## Design at a glance

[@tbl:design] summarizes the design of the two linked studies. Both are synthetic: worlds are generated, both arms observe the same admissible history within a world, and the evaluator may use hidden states when scoring the realized decisions. The unit of uncertainty is the paired world or shared label, not an individual agent or day.

| Element | Study I: report timing | Study II: expiry and substitution |
|:---|:---|:---|
| Research question | Does buying a report at the latest actionable snapshot reduce stock imbalance? | Can stocking a flexible substitute reduce lost sales without increasing expiry costs? |
| Unit of analysis | One replenishment episode on one synthetic demand path | One 9-day shop episode on one synthetic demand path |
| Comparator | `opening_report`: purchase at clock zero and order at the deadline | `separate_stock`: one-day order assuming zero substitution in forecasts |
| Proposed rule | `deadline_report`: purchase at the latest snapshot whose release is actionable | `substitution_stock`: joint one-day order anticipating one-way substitution and consuming old stock first |
| Information boundary | Both arms see only purchased, released reports at ordering; evaluator scores terminal regime and mismatch | Both arms observe the same realized inventory and sales history; consumers keep the same substitution behavior in both arms; policies differ in forecast treatment of acceptance |
| Primary score and units | Inventory and report cost per replenishment episode (holding + shortage + report fee; lower is better) | Lost-sales and waste cost per shop episode (ordering + carrying + shortage + disposal; lower is better) |
| Recovery endpoint | Absolute unit mismatch at the service deadline | Units left unserved after actual substitution |
| Mechanism setting | `lead = 2`, `report_lag = 1`, `persistence = 0.92`, `accuracy = 0.87`, `report_fee = 1`, holding 2, shortage 3, order quantities 4 or 14 | `acceptance = 0.80`, `capacity = 8`, `spike_a = 0.38`, `spike_b = 0.25`, `waste_cost = 2`, `order_cost = 0.6`, `carry_cost = 0.8`, `shortage_cost = 4` |
| Stress setting | `lead = 5`, `report_lag = 2`, `persistence = 0.78`; supplier and report delays shrink the actionable window | `acceptance = 0.18`, `capacity = 7`, `spike_a = 0.68`, `waste_cost = 3`; substitution is less reliable and demand spikes are more frequent |
| Sample sizes | Development n = 64; historical mechanism n = 128 and stress n = 128; independent validation n = 512 per setting; preregistered replication n = 512 shared labels per setting | Development n = 64; historical mechanism n = 128 and stress n = 128; independent validation n = 512 per setting; preregistered replication n = 512 shared labels per setting |
| Pairing and uncertainty | Paired within world or label; gain oriented positive for proposal; paired standard error and 1.96 SE intervals; no pooling across settings or studies | Paired within world or label; gain oriented positive for proposal; paired standard error and 1.96 SE intervals; no pooling across settings or studies |
: Design at a glance for the two linked inventory studies. Values are taken from `studies/primary/design.json`, `studies/second/design.json`, the matching `protocol.json` files, and the phase summaries in `evidence/primary.json` and `evidence/second.json`; all worlds are synthetic. {#tbl:design}

## Study I: report timing against the replenishment clock

A single stockkeeping item faces service at week $D=7$, with a replenishment lead time $L$ and a binary replenishment order restricted to 4 or 14 units. Demand at the service deadline follows a symmetric two-state Markov regime with persistence $\rho$; a paid report at snapshot $s$ is a noisy indicator of the regime at $s$ with accuracy $a$, released after a reporting lag $l$. The buyer orders at the last feasible cutoff $T=D-L$, and a late order cannot fill deadline demand. Both arms choose whether to buy one report before seeing its signal, using the report's forecast reduction in expected inventory loss relative to the prior. The opening arm may buy at snapshot zero; the deadline arm may buy at the latest snapshot whose release arrives by the cutoff.

Given a report value $r$ at snapshot $s$, the terminal high-demand probability is

$$
\Pr(H_D=1\mid R_s=r)=
\frac{1}{2}+(2r-1)\left(a-\frac{1}{2}\right)(2\rho-1)^{D-s}.
$$ {#eq:report-posterior}

[@eq:report-posterior] shows why snapshot age $D-s$ matters: the predictive influence decays with the persistence eigenvalue $2\rho-1$, so a fresher snapshot can carry more value only while a feasible order remains. The evaluation score combines shortage cost $3$ per unfilled unit, holding cost $2$ per leftover unit and the report fee $1$; the recovery endpoint counts absolute unit mismatch at the deadline. Development uses $L=4$, mechanism uses $L=2, l=1, \rho=0.92$, and stress uses $L=5, l=2, \rho=0.78$.

::: {.definition #def:actionable-report title="Actionable report snapshot"}
A report requested at snapshot $s$ with release lag $l$ is actionable for a replenishment order with lead time $L$ and service deadline $D$ when some ordering time $T$ satisfies $s+l \le T$ and $T+L \le D$. Equivalently, the snapshot is actionable exactly when $s+l+L \le D$, so the latest actionable snapshot is $s^*=D-L-l$. The opening arm uses snapshot $0$; the deadline arm uses $s^*$ when $s^*\ge 0$ and otherwise no later snapshot is actionable.
:::

The equivalence in [@def:actionable-report] is checked in `formal/Paired.lean` by the theorem `actionable_purchase`. It implies that the stressed setting $D=7, L=5, l=2$ has $s^*=0$, so both arms face the same snapshot and the same decision for every realization; no signal difference is hidden behind a score tie.

::: {.proposition #prop:unit-report-fee title="Accuracy threshold for a unit-priced report"}
Consider equal prior odds, terminal demand taking the low order quantity 4 or high order quantity 14, holding cost 2 per leftover unit, shortage cost 3 per unfilled unit, and a symmetric binary report with accuracy $a\in[1/2,1]$. With a report fee of 1, purchasing the report strictly lowers expected cost if and only if $a>16/25=0.64$; at $a=16/25$ the expected value of the report equals the fee. This is a conditional property of the stated finite decision problem, proved in `formal/Integrated.lean` as `primary_report` and `primary_exact_fee`, not an empirical estimate.
:::

## Study II: expiry and substitution in replenishment

A shop sells two products over a 9-day episode with total shelf capacity 8. Each morning fresh units arrive before demand is served; stock left from the previous day expires at closing after first-in-first-out consumption, while unsold fresh units can carry over for one day at carrying cost $0.8$ per unit. Product 1 is preferred and product 2 can substitute for it only when the customer accepts; demand for each product is low (2 units) or high (5 units) with spike probabilities `spike_a` and `spike_b`, and acceptance is drawn independently each day with probability $A$. Expired units incur disposal cost `waste_cost` at closing each day, and on the final day unsold fresh leftovers also incur `waste_cost` instead of carrying cost. Both policies re-optimize each morning by minimizing expected one-day cost with order cost $0.6$ per unit, shortage cost $4$ per unmet request, the stated carrying cost per fresh unit held to the next day, and the stated disposal cost. The proposed rule includes the acceptance probability in its forecasts; the comparator assumes zero substitution in its forecasts while realized consumers in both arms use the same actual acceptance behavior.

The accepted substitution flow in [@eq:substitution-flow] is

$$
S = A\min\{(D_1-I_1)_+,(I_2-D_2)_+\},
$$ {#eq:substitution-flow}

where $A$ indicates acceptance, $D_i$ is requested demand and $I_i$ is available opening stock after replenishment. Accepted substitutions reduce both preferred-product shortages and spare substitute stock. The mechanism setting has acceptance $0.80$ and capacity $8$; the stress setting lowers acceptance to $0.18$, capacity to $7$, raises `spike_a` to $0.68$ and raises `waste_cost` to $3$. Development changes only acceptance to $0.30$.

::: {.proposition #prop:waste-tradeoff title="Cost condition for additional waste"}
Let `saved` be the reduction in unmet requests, `wasteDelta` the increase in discarded units (ordinary expiry plus terminal disposal), `heldDelta` the change in carried units, and `purchaseDelta` the change in ordered units. Unit balance gives `purchaseDelta = saved + wasteDelta`. With order cost $c_o$, carrying cost $c_h$, shortage cost $c_s$ and waste cost $c_w$, the total-cost change is negative exactly when

$$
c_h\,\text{heldDelta} + (c_o+c_w)\,\text{wasteDelta}
< (c_s-c_o)\,\text{saved}.
$$ {#eq:waste-tradeoff}

The condition in [@eq:waste-tradeoff] is proved in `formal/Integrated.lean` as `second_balance`; it makes explicit that a lower total cost can coexist with higher waste when saved shortage charges and avoided carrying costs outweigh extra purchase and disposal costs.
:::

In validation mechanism worlds, the substitution rule lowered cost while increasing discarded units: the condition in [@prop:waste-tradeoff] held for total cost because shortage savings exceeded the combined order and disposal terms, but the separate terminal-disposal accounting still increased. This distinction between total cost and waste is evaluated in Results.

## Paired estimand, uncertainty and derived contrasts

Let $s_{i,\mathrm{base}}$ and $s_{i,\mathrm{prop}}$ be the scores for world or label $i$ for the comparator and proposed policy. Both linked studies minimize cost, so the oriented paired gain is positive when the proposal improves the score:

::: {.definition #def:paired-gain title="Oriented paired gain"}
For a cost score with direction "lower is better", the paired gain on world or label $i$ is $g_i = s_{i,\mathrm{base}} - s_{i,\mathrm{prop}}$; for a score with direction "higher is better", it is $g_i = s_{i,\mathrm{prop}} - s_{i,\mathrm{base}}$. Positive $g_i$ favors the proposed policy, negative $g_i$ favors the comparator, and $g_i=0$ is an exact tie on that world or label.
:::

Using [@def:paired-gain], for $n$ paired worlds or labels the estimate and its Monte Carlo standard error are

$$
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}g_i,\qquad
\widehat{\mathrm{SE}}(\widehat{\Delta})=
\sqrt{\frac{\sum_{i=1}^{n}(g_i-\widehat{\Delta})^2}{n(n-1)}}.
$$ {#eq:paired-estimator}

[@eq:paired-estimator] retains within-label dependence when the same labels appear in mechanism and stress settings. A paired interval formed as $\widehat{\Delta}\pm1.96\,\widehat{\mathrm{SE}}$ describes Monte Carlo uncertainty under the specified generator; it does not address model misspecification, multiplicity across exploratory cells, or uncertainty about a real population. The original historical experiment used 64 development worlds and 128 worlds in each of mechanism and stress; independent validation used 512 fresh worlds per study and setting; the prospective replication used 512 fresh labels per study with the same labels reused across mechanism, stress and restored settings.

For the historical validation shift, we orient each score difference toward the proposal and keep the same label $i$ across mechanism and stress:

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:stress-shift}

Shift is the mean of $s_i$ in the study's own score units; its posterior standard deviation under uniform simplex weights on observed labels measures sensitivity to their relative weights and cannot capture outcomes absent from the simulations. For the prospective restoration, if $r$ restores one factor of the stressed setting, the paired restoration contrast is

$$
d_i=g_i(r)-g_i(\mathrm{stress}),\qquad
\bar d=\frac{1}{n}\sum_i d_i,\qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The interaction between two parameter moves in the exploratory grids is defined for each label by

$$
I_i=\bigl[g_i(a_1,b_1)-g_i(a_0,b_1)\bigr]-\bigl[g_i(a_1,b_0)-g_i(a_0,b_0)\bigr].
$$ {#eq:twofactors}

[@eq:pairedrestore] measures how the policy comparison changes when one factor is restored; a positive value can arise even when both policies deteriorate. [@eq:twofactors] has the units of gain, and a small average interaction can coexist with different gains across a grid.

## Earlier four-stage chain and controls

The earlier four-stage chain is a separate 36-week model connecting retailer, wholesaler, distributor and factory. Each stage starts with 12 shelf units, zero backlog and zero outstanding orders. Retail demand follows a two-state Markov chain, starting low before week one; customer arrivals are binomial draws with nine trials and probability 0.28 or 0.70 given the state. Development transition probabilities for entering or remaining high are 0.15 and 0.84. The held-out generator uses 0.24 and 0.78, lower lane capacity and more frequent two-week transit; the filters keep the development law. Address-keyed draws fix potential capacity and transit by lane and week so past actions cannot advance an exogenous random stream.

Each week receipts enter stock first, previous-week orders enter the supply queue, and each desk fills the oldest requirement up to stock and lane capacity; dispatch enters one- or two-week transit. Customer sales leave the chain and external production enters it. The replenishment order is placed after fulfillment. A paid report requested at $t$ records whether customer demand at $t-2$ reached five units and becomes available at $t+1$. Only the retailer sees original demand; each upstream desk sees its local orders and released reports. The binomial law gives the report likelihood $L_z(D_s)$ at recorded week $s$:

$$
b_s^+(d)=\frac{b_s^-(d)L_z(d)}{\sum_e b_s^-(e)L_z(e)},\qquad
b_t=b_s^+P^{\,t-s}.
$$ {#eq:supply-report-timestamp}

A downstream order affects the EWMA and can trigger a purchase; it never enters the retail report likelihood in [@eq:supply-report-timestamp]. Report availability fixes when the belief can change.

::: {.definition #def:inventory-position title="Inventory position"}
Shelf stock $S$ plus inbound commitments $C$ minus outbound backlog $B$ is the inventory position. Commitments partition into requests awaiting transmission, orders queued at the supplier, and physical goods in transit.
:::

Using [@def:inventory-position], if receipts are $R$, fill is $F$, new downstream requests are $D$, local orders are $Q$, and supplier-confirmed cancellations are $K$, the signed ledger increments by $Q-K-D$:

$$
(S+R-F)+(C-R+Q-K)-(B+D-F)=(S+C-B)+Q-K-D.
$$ {#eq:position-invariance}

::: {.proposition #prop:lead-time-orders title="Receipt and fulfillment invariance under fixed obligations"}
If initial positions, downstream request streams, cancellation streams and order-up-to targets agree, physical receipt and fulfillment timing cancel from the position recursion and orders agree by induction. A controller using receipt-dependent targets need not satisfy the premise.
:::

The Lean file `formal/Domain.lean` proves [@eq:position-invariance] and commitment balance across the three disjoint ledger components. The simulation uses firm orders ($K=0$) and checks both per-stage commitment balances and global material conservation on every tick. Capacity and transit may change physical service at the same position, as [@prop:lead-time-orders] states.

All rules in the 36-week chain cap replenishment at ten items per week. Base stock targets a position of 16. The bounded EWMA uses weight 0.28 with forecasts clipped to $[1,8]$ and targets four plus 2.65 times its local forecast. Upstream report policies blend 45% of that local forecast with 55% of the filtered retail mean before setting the target. The periodic arm buys every fourth eligible week. The adaptive arm buys when the high-state probability lies in $[0.27,0.73]$ and the new order departs from the previous EWMA by at least two units. Both policies cap purchases at eight per upstream desk and exclude reports that would arrive after the horizon. The service-adjusted score in [@eq:supply-service-credit] is

$$
J=0.24\sum_{t,i}S_{ti}+2\sum_t B_{t,0}
 +0.65\sum_{t,i>0}B_{ti}+1.75\,N_{\mathrm{miss}}+N_{\mathrm{buy}},
$$ {#eq:supply-service-credit}

where $S_{ti}$ is stock, $B_{ti}$ is backlog at stage $i$, $N_{\mathrm{miss}}$ counts demand not filled in its request week, and $N_{\mathrm{buy}}$ counts purchases. Recovery of the demand regime is measured by a Brier loss on upstream probabilities. The earlier fixed-coverage purchase experiment uses 52-week paths with 4 warm-up weeks and 48 scored weeks; it is distinct from the 36-week stochastic chain and the linked studies.

::: {.proposition #prop:equal-calendar-fees title="Equal fees across purchase phases"}
For phase $p$ in $\{0,1,2,3\}$, purchases occur in week $5+p+4b$ for block index $0\le b<12$. Each phase gives 12 distinct purchase weeks, all allowing delivery by week 53. The three upstream desks pay for 36 reports under every phase, so the observed difference in total cost between two paid phases equals the difference in their operating costs.
:::

[@prop:equal-calendar-fees] is proved in `formal/Domain.lean` (`phase_purchase_calendar` and `expected_fees_of_phase`); the matching executable check is `scripts/domain_check.py`. The pilot and follow-up reprice the observed periodic schedule on 10 matched paths, and the lead-time extension varies physical shipment delay on 32 paired demand paths at fixed target coverage of six weeks and a report fee of 2.

::: {.example #ex:ledger-microcase title="Receipt invariance and a lagged posterior"}
The receiving desk of [@def:inventory-position] has eight units on the shelf, seven outstanding commitments and three units of backlog, so its inventory position is $8+7-3=12$. Receipt of four units moves them from commitments to the shelf, leaving shelf stock 12, commitments 3 and backlog 3; the position is $12+3-3=12$, unchanged as required by [@eq:position-invariance]. In an independent filter calculation, a fair prior reweighted by likelihoods $1/4$ for low demand and $3/4$ for high demand gives posterior probability $3/4$ at the snapshot; one transition with high-state probabilities $1/5$ from low and $4/5$ from high gives $(1/4)(1/5)+(3/4)(4/5)=13/20=0.65$ for the lagged high state. These two values match the `microcase` record in `evidence/generative.json` (`receipt_position` 12 and `lagged_high` 0.65).
:::

The simulated ledger checks complement the algebraic identity. Tests exercise commitment partition, nonnegative material conservation and exact order trajectories. The algebraic statements in [@prop:lead-time-orders] and [@eq:position-invariance] are conditional on their premises; real supply chains may forecast from observed delivery delays, revise promises, substitute across stock-keeping units, expedite orders or cancel from multiple queues.

## Independent simulation protocol

The validation protocol separates aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world, both policies receive the same admissible observations, and a second evaluator reconstructs charges and recovery from realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

For Study I, the validation generator starts with the demand regime at service and samples earlier states backward; this works because the symmetric two-state chain starts at stationarity and is reversible. Separately generated report errors are applied after reconstructing the path. The evaluator prices stock remaining after service, counts requests left unmet and checks whether each purchased report could arrive before commitment. A separate calculation conditions on each report value and propagates service-demand distributions one transition at a time: holding persistence at 0.92 and lead time at two weeks, the expected saving from the deadline policy declines from 1.983 to 1.105 cost units as reporting lag increases from one to two weeks (`evidence/diagnostics-primary.json`). When lead time plus lag equals the service deadline, clock zero is the only available snapshot and both arms face the same decision for every signal.

For Study II, the validation evaluator tracks individual units in arrival order through a unit queue; each purchased unit must leave through a sale, ordinary expiry or disposal at the study horizon. A reachability check enumerates both demand levels and both acceptance states at every reachable paired inventory state. The pairing holds demand and acceptance draws fixed across arms, and the comparison rule retains the same realized substitution behavior while omitting substitution from its own forecasts. All outcomes, including ties, adverse comparisons and component decompositions, are retained in the ledgers.

## Prospective protocol and exploratory analysis

The public registration commit fixes both protocols before any replication labels are drawn. The primary estimate is the mean gain under stress in each study's own units; mechanism gain, stress-minus-mechanism shift and recovery contrasts are secondary. The diagnostic intervention restores one factor of the stress setting to its mechanism value—lead time from 5 to 2 for Study I, acceptance from 0.18 to 0.80 for Study II—reuses the same labels and contributes no independent observations. All 512 labels are analyzed with no outcome-based stopping rule or significance screening. Exploratory sensitivity grids were chosen after inspecting registered outcomes; they reuse the same 512 public labels, vary a factor and a nuisance parameter in two-by-four or two-by-five cells, and describe behavior inside the simulators rather than independent replication. The recovery-weight and omission-margin analyses are likewise post hoc and labeled as exploratory in Discussion.
