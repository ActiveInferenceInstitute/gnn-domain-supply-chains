import FepSketches.finite_probability
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace SupplyPaired

/-- An on-time report requires room for both reporting and physical replenishment after its snapshot. -/
theorem actionable_purchase
    (snapshot reportLag lead deadline : ℕ) :
    (∃ order : ℕ, snapshot + reportLag ≤ order ∧ order + lead ≤ deadline) ↔
      snapshot + reportLag + lead ≤ deadline := by
  constructor
  · rintro ⟨order, released, received⟩
    omega
  · intro feasible
    exact ⟨snapshot + reportLag, le_rfl, feasible⟩

/-- Each one-way substitution removes exactly one unmet preferred request and uses one spare unit. -/
theorem substitution_unit_balance
    (gap room substituted : ℕ) (hgap : substituted ≤ gap) (hroom : substituted ≤ room) :
    (gap - substituted) + (room - substituted) + 2 * substituted = gap + room := by
  omega

#print axioms actionable_purchase
#print axioms substitution_unit_balance

end SupplyPaired
