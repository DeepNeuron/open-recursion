import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Overlap
open Finset
variable {I J : Type}

/-- Retained modes s and omitted modes t. A acts within the retained
subspace, B maps omitted coordinates into it. The assumption on A
follows from the aggregate sign on inputs supported on s. -/
theorem compatible (s : Finset I) (t : Finset J) (A : I → I → ℝ) (B : I → J → ℝ)
    (good : ∀ x : I → ℝ, 0 ≤ ∑ i ∈ s, (∑ k ∈ s, A i k * x k) *
      (x i - ∑ k ∈ s, A i k * x k)) :
    (∀ (x : I → ℝ) (y : J → ℝ), 0 ≤ ∑ i ∈ s,
      ((∑ k ∈ s, A i k * x k) + ∑ j ∈ t, B i j * y j) *
      (x i - ((∑ k ∈ s, A i k * x k) + ∑ j ∈ t, B i j * y j))) ↔
    ∀ i ∈ s, ∀ j ∈ t, B i j = 0 := by
  classical
  constructor
  · intro h i hi j hj
    have probe := h (fun _ => 0) (fun k => if j = k then 1 else 0)
    simp [mul_ite, hj, ← sq] at probe
    have single := single_le_sum (f := fun k => B k j ^ 2)
      (fun k _ => sq_nonneg _) hi
    exact sq_eq_zero_iff.mp (le_antisymm (single.trans probe) (sq_nonneg _))
  · intro zero x y
    have eq (i : I) (hi : i ∈ s) : (∑ j ∈ t, B i j * y j) = 0 :=
      sum_eq_zero fun j hj => by rw [zero i hi j hj, zero_mul]
    refine (good x).trans_eq (sum_congr rfl fun i hi => ?_)
    rw [eq i hi, add_zero]

end Overlap
#print axioms Overlap.compatible
