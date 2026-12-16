import FepSketches.finite_probability
import Mathlib.Tactic.Ring

namespace ValidationSupplyChains

theorem latest_snapshot (t lag lead due : ℕ) (h : lag + lead ≤ due) :
    t + lag + lead ≤ due ↔ t ≤ due - (lag + lead) := by
  omega

#print axioms latest_snapshot

theorem inventory_partition (old fresh sold : ℕ) (h : sold ≤ old + fresh) :
    sold + (old - sold) + (old + fresh - max old sold) = old + fresh := by
  omega

#print axioms inventory_partition

theorem waste_contrast (ordinary₁ ordinary₂ terminal₁ terminal₂ : ℝ) :
    (ordinary₂ + terminal₂) - (ordinary₁ + terminal₁) = (ordinary₂ - ordinary₁) + (terminal₂ - terminal₁) := by
  ring

#print axioms waste_contrast

end ValidationSupplyChains
