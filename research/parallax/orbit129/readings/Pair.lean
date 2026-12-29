import Mathlib.Tactic.NormNum
import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

import Lean

namespace Orbit
open Finset
variable {I B : Type}

theorem pivot (s : Finset I) (t : Finset B) (π : I → B)
    (u : I → ℕ) (v : B → ℕ) (p R : ℝ)
    (hp : 0 ≤ p) (h1 : p ≤ 1)
    (into : ∀ i ∈ s, π i ∈ t)
    (inj : ∀ i ∈ s, ∀ j ∈ s, π i = π j → i = j)
    (onto : ∀ j ∈ t, ∃ i, ∃ _hi : i ∈ s, π i = j)
    (hw : ∀ i ∈ s, v (π i) ≤ u i)
    (hmoment : ∑ j ∈ t, p^(v j) = R) :
    ∑ i ∈ s, p^(u i) ≤ R := by
  rw [← hmoment]
  calc
    _ ≤ ∑ i ∈ s, p^(v (π i)) :=
      sum_le_sum fun i hi => pow_le_pow_of_le_one hp h1 (hw i hi)
    _ = _ := sum_bij (fun i _ => π i) into inj onto (fun _ _ => rfl)

theorem pivotImage (s : Finset I) (t : Finset B) (π : I → B)
    (u : I → ℕ) (v : B → ℕ) (p R : ℝ)
    (hp : 0 ≤ p) (h1 : p ≤ 1)
    (into : ∀ i ∈ s, π i ∈ t)
    (inj : ∀ i ∈ s, ∀ j ∈ s, π i = π j → i = j)
    (_onto : ∀ j ∈ t, ∃ i, ∃ _hi : i ∈ s, π i = j)
    (hw : ∀ i ∈ s, v (π i) ≤ u i)
    (hmoment : ∑ j ∈ t, p^(v j) = R) :
    ∑ i ∈ s, p^(u i) ≤ R := by
  classical
  have sub : s.image π ⊆ t := by
    exact image_subset_iff.mpr into
  have reindex : (∑ j ∈ s.image π, p^(v j)) = ∑ i ∈ s, p^(v (π i)) := by
    exact sum_image (fun i hi j hj e => inj i hi j hj e)
  have pad : (∑ j ∈ s.image π, p^(v j)) ≤ ∑ j ∈ t, p^(v j) := by
    exact sum_le_sum_of_subset_of_nonneg sub (fun j _ _ => pow_nonneg hp (v j))
  have bound : (∑ i ∈ s, p^(u i)) ≤ ∑ i ∈ s, p^(v (π i)) := by
    exact sum_le_sum fun i hi => pow_le_pow_of_le_one hp h1 (hw i hi)
  exact ((bound.trans_eq reindex.symm).trans pad).trans_eq hmoment
end Orbit

#print axioms Orbit.pivot
#print axioms Orbit.pivotImage

open Lean Meta
run_meta do
  let a ← getConstInfo ``Orbit.pivot
  let b ← getConstInfo ``Orbit.pivotImage
  unless ← isDefEq a.type b.type do throwError "different theorem types"
  let some term := b.value? | throwError "missing proof"
  if term.getUsedConstants.contains a.name then
    throwError "second proof calls the first"
  logInfo "Orbit pair: types match and the second proof does not call the first"
