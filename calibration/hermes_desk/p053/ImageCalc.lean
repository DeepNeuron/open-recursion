import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset

namespace Orbit
open Finset
variable {I B : Type}

theorem pivotImageCalc (s : Finset I) (t : Finset B) (π : I → B)
    (u : I → ℕ) (v : B → ℕ) (p R : ℝ)
    (hp : 0 ≤ p) (h1 : p ≤ 1)
    (into : ∀ i ∈ s, π i ∈ t)
    (inj : ∀ i ∈ s, ∀ j ∈ s, π i = π j → i = j)
    (_onto : ∀ j ∈ t, ∃ i, ∃ _hi : i ∈ s, π i = j)
    (hw : ∀ i ∈ s, v (π i) ≤ u i)
    (hmoment : ∑ j ∈ t, p^(v j) = R) :
    ∑ i ∈ s, p^(u i) ≤ R := by
  classical
  rw [← hmoment]
  calc
    _ ≤ ∑ i ∈ s, p^(v (π i)) :=
      sum_le_sum fun i hi => pow_le_pow_of_le_one hp h1 (hw i hi)
    _ = ∑ j ∈ s.image π, p^(v j) :=
      by
        symm
        exact sum_image (fun i hi j hj e => inj i hi j hj e)
    _ ≤ _ := sum_le_sum_of_subset_of_nonneg (image_subset_iff.mpr into)
      (fun j _ _ => pow_nonneg hp (v j))
end Orbit
