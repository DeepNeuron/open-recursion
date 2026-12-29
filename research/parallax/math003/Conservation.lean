import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Concentration
open Finset
variable {I X : Type}

/-- Within one level the signed projection has coefficients c * z i.
The centering equation is exactly the defining equation for c. -/
theorem levelSplit (s : Finset I) (a z : I → ℝ) (c : ℝ)
    (signs : ∀ i ∈ s, z i ^ 2 = 1)
    (mean : ∑ i ∈ s, a i * z i = s.card * c) :
    ∑ i ∈ s, a i ^ 2 = s.card * c^2 + ∑ i ∈ s, (a i - c * z i)^2 := by
  have zero : ∑ i ∈ s, (a i * z i - c) = 0 := by
    rw [sum_sub_distrib, mean, sum_const, nsmul_eq_mul, sub_self]
  calc
    _ = ∑ i ∈ s, (c^2 + (a i - c * z i)^2 + 2*c*(a i * z i - c)) := by
      refine sum_congr rfl fun i hi => ?_
      nlinarith only [congrArg (fun u => c^2*u) (signs i hi)]
    _ = _ := by rw [sum_add_distrib, sum_add_distrib, ← mul_sum, zero, sum_const,
                     nsmul_eq_mul, mul_zero, add_zero]

/-- Weights 1, k and 1/k give the three conserved totals on nonempty levels. -/
theorem weighted (s : Finset I) (w v p r : I → ℝ)
    (split : ∀ i ∈ s, v i = p i + r i) :
    ∑ i ∈ s, w i * v i = (∑ i ∈ s, w i * p i) + ∑ i ∈ s, w i * r i := by
  rw [← sum_add_distrib]
  exact sum_congr rfl fun i hi => by rw [split i hi, mul_add]

/-- A projection of a vector supported on t has energy at most the
support fraction times the original energy. No cancellation assumed. -/
theorem support (t : Finset I) (a z : I → ℝ) (signs : ∀ i ∈ t, z i ^ 2 = 1) :
    (∑ i ∈ t, a i * z i)^2 ≤ (∑ i ∈ t, a i ^ 2) * t.card := by
  have h := sum_mul_sq_le_sq_mul_sq t a z
  rw [sum_congr (s₂ := t) (g := fun _ => (1 : ℝ)) rfl signs, sum_const,
    nsmul_eq_mul, mul_one] at h
  exact h

lemma aggregate (s : Finset I) (v P : I → ℝ) (hP : ∀ i ∈ s, 0 ≤ P i)
    {C : ℝ} (hc : 0 ≤ C) (diag : ∀ i ∈ s, v i ^ 2 ≤ C * P i ^ 2) :
    (∑ i ∈ s, v i)^2 ≤ C * (∑ i ∈ s, P i)^2 := by
  rw [sq, sq, sum_mul, sum_mul, mul_sum]
  refine sum_le_sum fun i hi => ?_
  rw [mul_sum, mul_sum, mul_sum]
  refine sum_le_sum fun j hj => ?_
  apply le_of_sq_le_sq _ (mul_nonneg hc (mul_nonneg (hP i hi) (hP j hj)))
  rw [mul_pow]
  exact (mul_le_mul (diag i hi) (diag j hj) (sq_nonneg _)
    (mul_nonneg hc (sq_nonneg _))).trans_eq (by ring)

/-- Block concentration. The analytic peak bound is a premise.
The dimension-adjusted fourth-moment parameter is specified without division. -/
theorem blocks (s : Finset I) (v P k L q : I → ℝ) {M C b : ℝ}
    (hm : 0 ≤ M) (hc : 0 ≤ C) (hp : ∀ i ∈ s, 0 ≤ P i)
    (hv : ∀ i ∈ s, 0 < v i) (hl : ∀ i ∈ s, 0 < L i)
    (limit : ∀ i ∈ s, L i ≤ k i * M)
    (fourth : ∀ i ∈ s, q i ≤ P i ^ 2 * v i)
    (ratio : ∀ i ∈ s, k i * v i ^ 3 ≤ C * L i * q i)
    (budget : ∑ i ∈ s, P i ≤ 4*b^2) :
    (∑ i ∈ s, v i)^2 ≤ 16*b^4*M*C := by
  have diag (i : I) (hi : i ∈ s) : v i ^ 2 ≤ M*C * P i ^ 2 := by
    apply le_of_mul_le_mul_left _ (mul_pos (hl i hi) (hv i hi))
    calc
      _ = L i * v i ^ 3 := by ring
      _ ≤ k i * M * v i ^ 3 :=
        mul_le_mul_of_nonneg_right (limit i hi) (pow_nonneg (hv i hi).le _)
      _ = M * (k i * v i ^ 3) := by ring
      _ ≤ M * (C * L i * q i) := mul_le_mul_of_nonneg_left (ratio i hi) hm
      _ ≤ M * (C * L i * (P i ^ 2 * v i)) := mul_le_mul_of_nonneg_left
        (mul_le_mul_of_nonneg_left (fourth i hi) (mul_nonneg hc (hl i hi).le)) hm
      _ = _ := by ring
  refine (aggregate s v P hp (mul_nonneg hm hc) diag).trans ?_
  exact (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (sum_nonneg hp) budget 2)
    (mul_nonneg hm hc)).trans_eq (by ring)

end Concentration
#print axioms Concentration.levelSplit
#print axioms Concentration.weighted
#print axioms Concentration.support
#print axioms Concentration.blocks

namespace Concentration
open Finset
variable {I : Type}

/-- L is total influence and Q is the sum of second moments of the
degree-divided slices. The termwise majorant follows by weighted CS. -/
theorem reciprocal (s : Finset I) (w d r : I → ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i) (hd : ∀ i ∈ s, 0 ≤ d i)
    (hr : ∀ i ∈ s, 0 ≤ r i) (inv : ∀ i ∈ s, d i * r i = 1) :
    (∑ i ∈ s, w i)^2 ≤ (∑ i ∈ s, d i * w i) * ∑ i ∈ s, r i * w i := by
  apply sum_sq_le_sum_mul_sum_of_sq_eq_mul
  · exact fun i hi => mul_nonneg (hd i hi) (hw i hi)
  · exact fun i hi => mul_nonneg (hr i hi) (hw i hi)
  · intro i hi
    calc
      _ = (d i * r i) * (w i)^2 := by rw [inv i hi, one_mul]
      _ = _ := by ring

/-- c = π²/4. The input capture estimate uses the pointwise
gradient bound proved on paper. Division by the capture fraction is avoided. -/
theorem rare (s : Finset I) (v P k L Q prob : I → ℝ) {M c b T γ : ℝ}
    (hm : 0 ≤ M) (hc : 0 ≤ c) (ht : 0 ≤ T) (hg : 0 < γ)
    (hp : ∀ i ∈ s, 0 ≤ P i) (hl : ∀ i ∈ s, 0 ≤ L i)
    (he : ∀ i ∈ s, 0 ≤ prob i)
    (recip : ∀ i ∈ s, v i ^ 2 ≤ L i * Q i)
    (cap : ∀ i ∈ s, γ * Q i ≤ prob i * (c * P i ^ 2))
    (dim : ∀ i ∈ s, k i * prob i ≤ T)
    (limit : ∀ i ∈ s, L i ≤ k i * M)
    (budget : ∑ i ∈ s, P i ≤ 4*b^2) :
    γ * (∑ i ∈ s, v i)^2 ≤ 16*b^4*M*c*T := by
  have diag (i : I) (hi : i ∈ s) : v i ^ 2 ≤ (M*c*T/γ) * P i ^ 2 := by
    rw [div_mul_eq_mul_div, le_div_iff₀ hg]
    calc
      _ ≤ L i * Q i * γ := mul_le_mul_of_nonneg_right (recip i hi) hg.le
      _ = L i * (γ * Q i) := by ring
      _ ≤ L i * (prob i * (c * P i ^ 2)) :=
        mul_le_mul_of_nonneg_left (cap i hi) (hl i hi)
      _ ≤ k i * M * (prob i * (c * P i ^ 2)) := mul_le_mul_of_nonneg_right
        (limit i hi) (mul_nonneg (he i hi) (mul_nonneg hc (sq_nonneg _)))
      _ = k i * prob i * (M*c * P i ^ 2) := by ring
      _ ≤ T * (M*c * P i ^ 2) := mul_le_mul_of_nonneg_right (dim i hi)
        (mul_nonneg (mul_nonneg hm hc) (sq_nonneg _))
      _ = _ := by ring
  have nn := div_nonneg (mul_nonneg (mul_nonneg hm hc) ht) hg.le
  have h := (aggregate s v P hp nn diag).trans
    (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (sum_nonneg hp) budget 2) nn)
  rw [div_mul_eq_mul_div, le_div_iff₀ hg] at h
  rw [mul_comm γ]
  exact h.trans_eq (by ring)

end Concentration
#print axioms Concentration.reciprocal
#print axioms Concentration.rare
