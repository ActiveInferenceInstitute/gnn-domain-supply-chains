# Interpretation of the original control

The adaptive-versus-periodic comparison isolates timing among reporting policies with similar fulfillment and equal purchase counts. The much better outcomes of base stock change the operational interpretation. A more timely report does not guarantee that an estimate blended into a local policy produces a good upstream replenishment target. Immediate fulfillment and a transparent component breakdown are necessary to interpret any credit advantage. The current Brier loss evaluates only the inferred high-demand regime.

The position proof assumes consistent counting of commitments and the same target and requirement paths when comparing order sequences. Real supply chains may forecast from observed delivery delays, revise promises, substitute across stock-keeping units, expedite orders, or cancel from multiple queues. The stochastic fixture has one item, calibrated threshold emissions and synthetic credits. Capacity and demand shifts occur together in the held-out scenario, so the observed difference cannot attribute sensitivity to one shift alone.

An empirical validation would log generation, receipt and publication times for retail demand, replenishment requests and status changes before reconstructing each desk's information set. A split by facility and future calendar period should freeze forecast and control settings and check ledger closure independently. Where purchase timing can be randomized within a budget, compare matched-cost schedules prospectively using fill, backlog age and physical inventory as separate outcomes. Calibrate the fee, holding and service weights from the corresponding units before using the credit objective for a real replenishment decision.

# Two linked experiments

The first experiment isolates a mechanism in the original problem. The second asks a distinct question with a new observation and decision model. Both use synthetic worlds. The development sample comprises 64 seeds. Two held-out settings reuse 128 new seeds, so estimates across these settings are dependent. Each contrast uses a single paired difference per world. A world containing multiple agents, events or factorial cells contributes one observation.

## Buying demand information before the order cutoff

A paid demand report is useful only when the replenishment decision can still act on it. This experiment isolates the timing constraint in a single commitment with a physical lead time. Demand at the service deadline follows a two-state Markov process with symmetric transitions. A report is a noisy snapshot of the regime at purchase. It is released after a separate reporting lag. The buyer may place a low or high replenishment order at the last feasible clock. A late order cannot fill deadline demand. Both arms choose whether to pay for one report using its forecast reduction in expected inventory loss before the signal is observed.

$$
\Pr(H_D=1\mid R_s=r)=
\frac{1}{2}+(2r-1)(a-\frac{1}{2})(2\rho-1)^{D-s}
$$ {#eq:m25de755cc11e}

Here $a$ is report accuracy, $\rho$ is regime persistence, and $D-s$ is the age of a snapshot at service. The opening arm can buy at clock zero. The deadline arm can buy at the latest snapshot whose release is still actionable. Both see only purchased, released reports when ordering, and estimate the terminal demand regime using the same known law. Their loss combines holding cost, shortage cost, and the report fee. The recovery diagnostic counts the physical inventory mismatch at the deadline.

We compare paired demand paths and potential report errors under a development lead time, a shorter lead time that opens space for fresher snapshots, and a stress setting in which report and material delays consume the purchase window. The latest usable report should have greater forecast value under positive persistence, conditional on its arriving in time. Purchase fees and asymmetric costs can leave both arms with the same optimal stock order or make both decline a purchase. The single commitment removes upstream behavioral feedback, so the result does not identify a network-wide inventory effect. A field study would timestamp report orders, release, replenishment commitment, receipt and actual demand, then preregister a randomized purchase-timing comparison across comparable order cycles. [@lee1997]

### Paired estimates

The comparator is opening report. The proposed rule is deadline report. The score measures inventory and report cost per replenishment episode, with lower scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 8.125 | 8.969 | 0.8438 | 2.21 | 0 |
| Mechanism | 128 | 9.219 | 8.031 | -1.188 | 1.467 | 0 |
| Stress | 128 | 9.688 | 9.688 | 0 | 0 | 128 |

All realized scores coincide under stress. The proposed rule improves the score in 0 stress worlds and worsens it in 0. Stored decision records differ in 0 worlds. The recovery measure is defined as follows. Absolute unit mismatch at the service deadline. Its stress means are 4.844 for the comparator and 4.844 for the proposal.

One stockkeeping item, one ordering deadline and known regime persistence omit multi-echelon feedback.

## Perishable stocking with a flexible substitute

When customers accept a substitute, shared capacity can make one product more valuable than its own sales forecast suggests. This experiment compares a substitution-aware order with a model that treats the products independently while observing the same realized shelf inventory. A shop opens with two products and fresh units arrive before demand. Stock from the prior day expires at closing after first-in-first-out consumption. New unsold units can carry over for one day. One product can substitute for the other's unfilled requests after its own customers are served. The environment draws daily demand spikes and a day-level acceptance condition independently.

$$
S= A\min\{(D_1-I_1)_+,(I_2-D_2)_+\}
$$ {#eq:mc57105a4e7d1}

Here (A) indicates acceptance, (D_i) is requested demand, and (I_i) is available opening stock following the replenishment. Accepted substitutions reduce both preferred-product shortages and leftover substitute stock by (S). Both policies choose integer orders under the same shelf capacity and minimize expected one-day cost. Both assign costs to unmet requests, purchases, expiring stock, and fresh carryover. On the last day, fresh leftovers incur disposal cost. The substitution-aware rule includes the acceptance probability in its forecasts. The comparison rule assumes zero substitution in its forecasts while the simulated consumers retain the same substitution behavior across arms.

We pair shops by demand and acceptance draws. The mechanism setting has substantial substitution acceptance, while the stress condition makes substitution less reliable and couples that change with tighter shelf capacity, more demand spikes and higher disposal cost. The expected benefit is therefore conditional on the spare substitute stock remaining available after native demand. We report cost and the number of requests left unserved after substitution. A field comparison would obtain opening inventory and expiration age by unit, attempted purchases by preferred item, accepted substitutions and disposals, then freeze forecast laws on previous stores before testing matched replenishment cycles. Because the policy uses a single-day objective, it can sacrifice future service for lower current expected cost.

### Paired estimates

The comparator is separate stock. The proposed rule is substitution stock. The score measures total cost per shop episode, including ordering and carrying charges, with lower scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 72.53 | 72.53 | 0 | 0 | 64 |
| Mechanism | 128 | 75.18 | 61.28 | -13.9 | 1.568 | 0 |
| Stress | 128 | 72.09 | 72.09 | 0 | 0 | 128 |

All realized scores coincide under stress. The proposed rule improves the score in 0 stress worlds and worsens it in 0. Stored decision records differ in 0 worlds. The recovery measure is defined as follows. Units left unserved after actual substitution. Its stress means are 7.125 for the comparator and 7.125 for the proposal.

Zero replenishment lead time and an exogenous all-or-none substitution event omit customer learning.

## Interpreting the contrasts

In [@fig:paired], a positive value favors the proposed policy after orienting each outcome to its preferred direction. Intervals describe Monte Carlo uncertainty under each specified generator. Reusing a seed across settings need not preserve every draw when program branches change. The intervals do not address model misspecification, repeated comparisons or uncertainty about real population parameters. A tie in a finite simulation leaves open differences on other histories.

![Squares show the original 128 pairs and circles the 512 new pairs. Whiskers extend 1.96 paired standard errors either side of each mean. Panels use different units.](figures/paired.png){#fig:paired width=100% fig-alt="Original and independently generated estimates under mechanism and stress. Positive differences favor the proposed rule."}

## How the advantage changes under stress

A score improvement counts as a win. We estimate the chance of a decisive pair and, conditional on a difference, the chance of a win. Both probabilities have independent symmetric beta priors with half-unit shapes. The table gives the posterior predictive probability of a win in a fresh simulation under each setting. When every pair ties, the conditional win probability stays at its prior.

For the magnitude comparison we orient each score difference $g$ so positive favors the proposal. We keep the same seed label $i$ across the two settings and calculate

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:md0883ca386be}

Shift is the mean of these changes in each study’s own score units. SD is the posterior standard deviation of the mean under uniform simplex weights on the observed seed labels. It describes sensitivity to their relative weights and cannot capture outcomes absent from the simulations.

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Reports | 0.3436 | 0.001938 | −1.188 | 1.456 |
| Substitution | 0.7761 | 0.001938 | −13.9 | 1.556 |

Both stress comparisons tie throughout. The first experiment loses its actionable timing window. In the second, lower substitution acceptance and more spikes leave the tested order rules with identical scores. The latter finding concerns these arms and costs only. Logs of unmet demand and refused substitutions would help distinguish genuine agreement from sales censored at stockout.

JAX computes the paired moments and predictive probabilities [@jaxteam]. RxInfer independently fits both probability factors [@bagaev2023]. Both use the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation.

# Independent validation

The benefit of a later report vanished at the ordering deadline. Substitution reduced lost sales, but the increase in terminal waste exceeded the reduction in ordinary expiry. In the following table, study I measures inventory and report cost and study II measures total shop cost. A positive gain favors the proposed policy. Each row has 512 paired comparisons. SE denotes the Monte Carlo standard error.

| Study and setting | Gain | SE | Wins | Ties | Losses |
|:---|---:|---:|---:|---:|---:|
| I · mechanism | 1.793 | 0.6997 | 175 | 0 | 337 |
| I · stress | 0 | 0 | 0 | 512 | 0 |
| II · mechanism | 11.26 | 0.8818 | 370 | 0 | 142 |
| II · stress | 0 | 0 | 0 | 512 | 0 |

## Study I. Report timing against the replenishment clock

Lee, So and Tang connect the value of sharing demand information to serial dependence in demand in a two-level supply chain [@lee2000sharing]. Here persistence determines how quickly a report loses predictive value. Pricing each report and imposing a final ordering time isolate the conditions under which that information can change one replenishment decision.

The validation generator starts with the demand regime at service and samples earlier states backward. This works because the symmetric two-state chain starts at stationarity and is reversible. Separately generated report errors are applied after reconstructing the path. The evaluator prices stock remaining after service, counts requests left unmet and checks whether each purchased report could arrive before commitment.

A separate calculation conditions on each report value and propagates the distribution of service demand one transition at a time. Holding persistence at 0.92 and lead time at two slots, the expected saving from the deadline policy declines from 1.983 to 1.105 cost units as reporting lag increases from one to two slots. The comparison includes the option to decline purchase. When lead time plus lag equals the service deadline, clock zero is the only available snapshot. Consequently both arms face the same decision for every signal.

A procurement trial would randomize the timing offer within matched product and supplier groups. Record late arrivals, declined reports and attempted purchases to distinguish a narrow decision window from low information quality.

Stress changed the mean gain by -1.793 (paired SE 0.6997). The complete policy outputs differed in 512 mechanism worlds and 0 stress worlds. The recovery endpoint was absolute unit mismatch at the service deadline. Its proposed-minus-comparator contrast was -2.07 under the mechanism and 0 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.0004873 to 0.0009728. Both positive estimates come entirely from smoothing. No stress win or loss was observed.

## Study II. Expiry and substitution in replenishment

Bassok, Anupindi and Akella analyze allocation across products with downward substitution in a single selling period [@bassok1999inventory]. The simulated shop permits one direction of substitution subject to customer acceptance. Carrying fresh units into the next day links successive orders, making the distinction between ordinary expiry and terminal write-off consequential.

The accounting check tracks individual units in arrival order. Each purchased unit must leave through a sale, ordinary expiry or disposal at the study horizon. On the original 128 mechanism paths the substitution policy leaves 4.156 fewer requests unmet per shop (paired standard error 0.324), while disposal rises by 0.789 units (0.151). The distinction between disposal and expiry changes the interpretation. Ordinary expiry falls by 0.602 units but the terminal write-off increases by 1.391.

On the 512 fresh mechanism paths, total disposal rose by 0.9531 units per shop (paired SE 0.07478). Ordinary expiry fell by 0.5215 units while terminal disposal rose by 1.475. The stopping rule therefore affects the answer to the waste question.

On the original paths, shortage charges fall by 16.625 cost units and carry charges fall by 1.819. Additional orders cost 2.967 and disposal costs increase by 1.578. The net saving of 13.898 therefore comes with more terminal stock. Under the study's disposal convention the joint objective fails despite the lower total cost. A reachability check enumerates both demand levels and both acceptance states at every reachable paired inventory. In development and stress both policies issue the same orders throughout.

A shop trial should measure attempted purchases and accepted substitutions separately, track cohorts beyond the nominal endpoint and compare terminal disposal with realized salvage. This would test whether the apparent waste increase survives a rolling horizon.

Stress changed the mean gain by -11.26 (paired SE 0.8818). The complete policy outputs differed in 512 mechanism worlds and 0 stress worlds. The recovery endpoint was units left unserved after actual substitution. Its proposed-minus-comparator contrast was -3.594 under the mechanism and 0 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.0004873 to 0.0009728. Both positive estimates come entirely from smoothing. No stress win or loss was observed.

# Prospective replication and sensitivity

We committed each protocol and the executable scoring rules to the public repository before drawing any labels for this replication. We used 512 fresh labels per study. Each label defines a matched comparison under the mechanism and stress settings. A diagnostic run restores one factor in the stress setting to its mechanism value. It shares that label and contributes no extra independent observation.

The primary estimate is the mean gain under stress. A positive gain favors the proposed policy in the study’s own units. Write $g_i(s)$ for the signed gain on label $i$ in setting $s$. If $r$ restores a single factor of the stress setting $s$, the paired sensitivity estimate and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. Parentheses below give paired standard errors. A tie means equal utility on one label. The last column counts ties on which the full reference outputs differ, including differences in reported probabilities.

## Report timing against the replenishment clock

Is replenishment lead time alone sufficient to reopen the ordering decision? The diagnostic changes `lead` from 5 to 2. We measure gain in inventory and report cost per replenishment episode.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0.6992 (0.7481) | 174 | 0 | 338 | 0 |
| Stress | 0 (0) | 0 | 512 | 0 | 0 |
| Restored | 0 (0) | 0 | 512 | 0 | 0 |

Stress minus mechanism was −0.6992 (0.7481). Restoration minus stress was 0 (0). The recovery endpoint was absolute unit mismatch at the service deadline. Its stress difference, proposed minus baseline, was 0 (0).

Shortening the lead time left the policy scores tied under stress. The remaining observation lag still limits how late information can be used. Lead time in isolation fails to explain the earlier advantage of waiting.

**Decision boundary.** For equal prior odds, a symmetric report on terminal demand and on-time orders restricted to four or fourteen units, a report costing one unit pays exactly above 64 percent accuracy. This threshold assumes holding and shortage costs of two and three per unit.

## Expiry and substitution in replenishment

Does higher substitution acceptance restore the tradeoff between shortages and disposal? The diagnostic changes `acceptance` from 0.18 to 0.8. We measure gain in lost-sales and waste cost per shop episode.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 10.9 (0.849) | 347 | 0 | 165 | 0 |
| Stress | 0 (0) | 0 | 512 | 0 | 0 |
| Restored | 0 (0) | 0 | 512 | 0 | 0 |

Stress minus mechanism was −10.9 (0.849). Restoration minus stress was 0 (0). The recovery endpoint was units left unserved after actual substitution. Its stress difference, proposed minus baseline, was 0 (0).

Raising acceptance alone did not separate the replenishment policies. Capacity, demand and disposal costs remained at their stressed values. This is a useful negative result for explanations based on substitution willingness alone.

**Decision boundary.** At fixed demand, fewer lost requests lower total cost only if the shortage saving net of ordering costs exceeds extra carrying costs and the combined purchase and disposal costs of additional waste, including terminal stock.

## Limits of the comparison

The two studies use different labels. The three settings within a study reuse labels, and the paired errors preserve this dependence. The restoration changes one parameter at the stressed values of all others. Its effect can differ at another point in the model. The Lean results establish conditional statements. The matching executable checks test their boundaries on constructed examples. Neither step establishes that the assumed data-generating process holds in the field.


# Exploratory sensitivity of the comparisons

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels. The comparisons describe what happens inside the simulators and supply no independent replication.

## Changing two assumptions together

Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$. We repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

## Order cost saved

Does shorter lead time become valuable when demand regimes last longer?

The proposal `deadline_report` competes with `opening_report`. Gain is measured in inventory and report cost per replenishment episode. The two gain columns vary `persistence`.

| Lead | Original 0.78, gain (SE) | Alternate 0.92, gain (SE) |
| --- | --- | --- |
| 5 | 0 (0) | 0 (0) |
| 4 | 0 (0) | 0 (0) |
| 3 | 0 (0) | -0.58984 (0.75621) |
| 2 | 0 (0) | 0.50391 (0.71229) |

The original endpoint change was 0 (0). The alternative change was 0.50391 (0.71229). Their paired interaction was **0.50391 (0.71229)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 512 labels, the pair of policy outputs for 512 and the pair of scores for 0. The gain changed for 0 labels. The winning policy switched strictly for 0. A policy output can include a probability even when the terminal action stays the same.

Under stress, shorter lead times move the recorded order time without changing either score. With persistence 0.92, gains at lead times three and two have finite-law expectations of 0.36846 and 1.10531 cost units. The sampled three-period mean has the opposite sign. A noisy estimate can obscure the value of a purchasable report.

## Waste and shortage cost saved

Does one extra inventory slot unlock a different substitution order?

The proposal `substitution_stock` competes with `separate_stock`. Gain is measured in lost-sales and waste cost per shop episode. The two gain columns vary `capacity`.

| Acceptance | Original 7, gain (SE) | Alternate 8, gain (SE) |
| --- | --- | --- |
| 0.18 | 0 (0) | 0 (0) |
| 0.335 | 0 (0) | 0 (0) |
| 0.49 | 0 (0) | 0 (0) |
| 0.645 | 0 (0) | 0 (0) |
| 0.8 | 0 (0) | 0 (0) |

The original endpoint change was 0 (0). The alternative change was 0 (0). Their paired interaction was **0 (0)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 512 labels, the pair of policy outputs for 0 and the pair of scores for 0. The gain changed for 0 labels. The winning policy switched strictly for 0. A policy output can include a probability even when the terminal action stays the same.

Demand realizations respond to acceptance, yet the policies always place the same orders. Enumeration found zero unequal reachable order states in all ten cells. Increasing capacity by one slot alone fails to create a difference under the stressed demand and waste assumptions. A follow-up should vary the waste charge and spike law jointly.

The two cover panels show these gains in their respective units. Bars represent one paired standard error within a cell. A line joins evaluated settings to guide the eye. It does not specify an interpolation law.

## What is recovery worth?

Let $g$ denote mean gain and $r$ the proposed policy’s mean recovery loss minus the baseline’s. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical tradeoff,

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score. The weight measures an additional preference and needs a separate justification before practical use.

## How concentrated is a strict lead?

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term is at most its capped part plus the positive excess. Sorting contributions from largest to smallest attains the worst removal. We report the smallest prefix that can erase the lead while retaining at least one label. A zero denotes an initial tie. If every pair favors one policy, no such prefix exists. The bound in [@eq:omitpairs] holds regardless of the probability that a particular pair goes missing.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 19 | 179 |
| Stress | 0 | 0 |
| Restored | 0 | 0 |

In the mechanism setting the order policy’s advantage can disappear after removing 19 selected episodes. The substitution policy’s advantage requires 179 omissions to erase. Under stress and after restoration both studies tie on the mean cost and recovery contrasts. Those ties alone do not identify how the underlying actions differed.

The accompanying Lean development proves the conditional inequalities and checks recorded comparisons. The proofs do not establish field validity or the appropriateness of any recovery weight.

## Locating the point where information loses value

In a two-level supply chain, serial dependence in demand can make sharing a demand history particularly valuable [@lee2000sharing]. In the present deadline model even an informative forecast may arrive too late to affect an admissible order. The stressed timing comparison returned equal scores and equal recorded outputs throughout. The substitution comparison did the same after acceptance increased. These observations narrow the explanation. Neither set of ties requires different orders whose costs happened to cancel.

The first comparison also illustrates why the frequency of winning matters alongside the mean. In the mechanism setting the proposed policy lost more often than it won, yet its mean saving was positive and smaller than its standard error. A few expensive shortages could dominate many small report charges. A cost decomposition by order deadline, fee and shortage would test this explanation directly.

For a field study, reserve later store-weeks and reconstruct which replenishments could still reach the shelf at every report time. For the substitution question, index eligible alternatives by remaining shelf life and record declined offers as well as accepted ones. A sale of a substitute cannot reveal the requests that were lost. Separate the effect of having a feasible alternative from willingness to accept it [@bassok1999inventory]. In a prospective replay, vary delivery slack at unchanged forecast quality and vary shelf capacity at unchanged acceptance. If actions still coincide when earlier information and spare capacity create genuine choice, the constraint explanation needs revision.
