import FepSketches.finite_probability

open scoped BigOperators

namespace Edition5.SupplyChains

/-- Starting at week five gives twelve complete four-week purchase blocks. -/
def reportWeek (phase : Fin 4) (block : Fin 12) : ℕ :=
  5 + phase.val + 4 * block.val

/-- A phase buys once in each block, and all orders can arrive by week 53. -/
theorem phase_purchase_calendar (phase : Fin 4) :
    Function.Injective (reportWeek phase) ∧
    ∀ block, 5 ≤ reportWeek phase block ∧ reportWeek phase block + 1 ≤ 53 := by
  constructor
  · intro left right h
    apply Fin.ext
    simp only [reportWeek] at h
    omega
  · intro block
    have hp := phase.isLt
    have hb := block.isLt
    simp only [reportWeek]
    omega

/-- Equal matched coverage fixes fees even under an arbitrary law over phases. -/
theorem expected_fees_of_phase (prior : FEP.FiniteLaw (Fin 4)) (fee : ℝ) :
    (∑ phase : Fin 4, prior phase * ∑ _ : Fin 12 × Fin 3, fee) = 36 * fee := by
  have total : (∑ _ : Fin 12 × Fin 3, fee) = 36 * fee := by
    simp [nsmul_eq_mul]
  simp only [total]
  rw [← Finset.sum_mul, prior.sum_one, one_mul]

#print axioms Edition5.SupplyChains.phase_purchase_calendar
#print axioms Edition5.SupplyChains.expected_fees_of_phase

/-- A receipt transfers a commitment to shelf stock; fulfilment transfers
stock and backlog together. Only a new obligation, order or cancellation
changes the position. Integers represent the signed net position. -/
theorem receipt_fulfillment_cancellation
    (shelf commitments backlog received filled demand ordered cancelled : ℤ) :
    (shelf + received - filled) + (commitments - received + ordered - cancelled) -
        (backlog + demand - filled) =
      (shelf + commitments - backlog) + ordered - cancelled - demand := by
  omega

/-- Commitment conservation reconciles the three non-overlapping ledger
components through the receipt, dispatch, placement and cancellation clocks. -/
theorem linked_commitment_conservation
    (unseen queue transit released dispatched received ordered cancelled total : ℤ)
    (balance : total = unseen + queue + transit) :
    total + ordered - received - cancelled =
      (unseen - released + ordered) + (queue + released - dispatched - cancelled) +
        (transit + dispatched - received) := by
  rw [balance]
  omega

#print axioms Edition5.SupplyChains.receipt_fulfillment_cancellation
#print axioms Edition5.SupplyChains.linked_commitment_conservation

end Edition5.SupplyChains
