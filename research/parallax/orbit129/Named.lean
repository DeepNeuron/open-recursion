import Mathlib.Tactic.NormNum
import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Orbit
open Finset
variable {I B : Type}

theorem pivotNamed (s : Finset I) (t : Finset B) (π : I → B)
    (u : I → ℕ) (v : B → ℕ) (p R : ℝ)
    (hp : 0 ≤ p) (h1 : p ≤ 1)
    (into : ∀ i ∈ s, π i ∈ t)
    (inj : ∀ i ∈ s, ∀ j ∈ s, π i = π j → i = j)
    (onto : ∀ j ∈ t, ∃ i, ∃ _hi : i ∈ s, π i = j)
    (hw : ∀ i ∈ s, v (π i) ≤ u i)
    (hmoment : ∑ j ∈ t, p^(v j) = R) :
    ∑ i ∈ s, p^(u i) ≤ R := by
  rw [← hmoment]
  have comparison : (∑ i ∈ s, p^(u i)) ≤ ∑ i ∈ s, p^(v (π i)) := by
    exact sum_le_sum fun i hi => pow_le_pow_of_le_one hp h1 (hw i hi)
  have bijection : (∑ i ∈ s, p^(v (π i))) = ∑ j ∈ t, p^(v j) := by
    exact sum_bij (fun i _ => π i) into inj onto (fun _ _ => rfl)
  exact comparison.trans_eq bijection
end Orbit
#print axioms Orbit.pivotNamed
