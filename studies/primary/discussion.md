## Buying demand information before the order cutoff

A paid demand report is useful only when the replenishment decision can still act on it. This experiment isolates the timing constraint in a single commitment with a physical lead time. Demand at the service deadline follows a two-state Markov process with symmetric transitions. A report is a noisy snapshot of the regime at purchase. It is released after a separate reporting lag. The buyer may place a low or high replenishment order at the last feasible clock. A late order cannot fill deadline demand. Both arms choose whether to pay for one report using its forecast reduction in expected inventory loss before the signal is observed.

$$
\Pr(H_D=1\mid R_s=r)=
\frac{1}{2}+(2r-1)(a-\frac{1}{2})(2\rho-1)^{D-s}

$$

Here $a$ is report accuracy, $\rho$ is regime persistence, and $D-s$ is the age of a snapshot at service. The opening arm can buy at clock zero. The deadline arm can buy at the latest snapshot whose release is still actionable. Both see only purchased, released reports when ordering, and estimate the terminal demand regime using the same known law. Their loss combines holding cost, shortage cost, and the report fee. The recovery diagnostic counts the physical inventory mismatch at the deadline.

We compare paired demand paths and potential report errors under a development lead time, a shorter lead time that opens space for fresher snapshots, and a stress setting in which report and material delays consume the purchase window. The latest usable report should have greater forecast value under positive persistence, conditional on its arriving in time. Purchase fees and asymmetric costs can leave both arms with the same optimal stock order or make both decline a purchase. The single commitment removes upstream behavioral feedback, so the result does not identify a network-wide inventory effect. A field study would timestamp report orders, release, replenishment commitment, receipt and actual demand, then preregister a randomized purchase-timing comparison across comparable order cycles. [@lee1997]
