import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Stability
open Finset
variable {I J : Type}

/-- At a saturated constraint the positive multiplier cannot help a
    feasible perturbation. The perturbation coordinates have zero
    first moment. -/
theorem dual (s : Finset I) (t : Finset J) (u w c : I → ℝ)
    (L : J → I → ℝ) (a : J → ℝ)
    (signs : ∀ j ∈ t, 0 ≤ a j)
    (feasible : ∀ j ∈ t, (∑ i ∈ s, L j i * u i) ≤ 0)
    (normal : ∀ i ∈ s, w i * c i = -(∑ j ∈ t, a j * L j i)) :
    0 ≤ ∑ i ∈ s, w i * c i * u i := by
  calc
    _ ≤ -(∑ j ∈ t, a j * ∑ i ∈ s, L j i * u i) := by
      exact neg_nonneg.mpr (sum_nonpos fun j hj =>
        mul_nonpos_of_nonneg_of_nonpos (signs j hj) (feasible j hj))
    _ = _ := by
      simp only [mul_sum, ← mul_assoc]
      rw [sum_comm, ← sum_neg_distrib]
      apply sum_congr rfl
      intro i hi
      rw [normal i hi, neg_mul, sum_mul]

theorem minimum (s : Finset I) (w c u : I → ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i)
    (h : 0 ≤ ∑ i ∈ s, w i * c i * u i) :
    (∑ i ∈ s, w i * (c i)^2) ≤ ∑ i ∈ s, w i * (c i + u i)^2 := by
  have hu : 0 ≤ ∑ i ∈ s, w i * (u i)^2 :=
    sum_nonneg fun i hi => mul_nonneg (hw i hi) (sq_nonneg _)
  have e : ∀ i, w i * (c i + u i)^2 =
      w i * (c i)^2 + 2*(w i*c i*u i) + w i*(u i)^2 := fun _ => by ring
  simp only [e, sum_add_distrib, ← mul_sum]
  linarith

/-- A coordinatewise box projection combined with a moment constraint. -/
theorem clipped (s : Finset I) (w x p q : I → ℝ) (b : ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i)
    (hm : ∑ i ∈ s, w i*x i*(q i-p i) = 0)
    (sat : ∀ i ∈ s, 0 ≤ (p i-b*x i)*(q i-p i)) :
    (∑ i ∈ s, w i*(p i)^2) + (∑ i ∈ s, w i*(q i-p i)^2) ≤
      ∑ i ∈ s, w i*(q i)^2 := by
  have e : ∀ i, w i*(q i)^2 = w i*(p i)^2 + w i*(q i-p i)^2 +
      2*b*(w i*x i*(q i-p i)) + 2*(w i*((p i-b*x i)*(q i-p i))) :=
    fun _ => by ring
  have h : 0 ≤ ∑ i ∈ s, w i*((p i-b*x i)*(q i-p i)) :=
    sum_nonneg fun i hi => mul_nonneg (hw i hi) (sat i hi)
  simp only [e, sum_add_distrib, ← mul_sum, hm]
  linarith

theorem support (s : Finset I) (cost mass : I → ℝ) (loss gain : ℝ)
    (repaid : loss ≤ ∑ i ∈ s, cost i)
    (cap : ∀ i ∈ s, cost i ≤ gain*mass i) :
    loss ≤ gain * ∑ i ∈ s, mass i := by
  rw [mul_sum]
  exact repaid.trans (sum_le_sum cap)

/-- Disjoint degree channels of one tree. -/
theorem selector (A B : ℝ) (hs : A^2+B^2 = 1) (h : A*B = 0) :
    A^2*B^2 = 0 ∧ (A+B)^2 = 1 := by
  constructor
  · rw [← mul_pow, h]; norm_num
  · nlinarith

theorem angular (a : ℝ) :
    (6*a+3*7*a+3*8*a+9*a)/8 = (15/2)*a := by ring

theorem floor_degree (D b : ℝ) (h : (15/2)*b ≤ D) (hb : 9269/1000 < b) :
    69 < D := by linarith

theorem ratio (D b M P : ℝ) (hb : 0 ≤ b) (hd : (15/2)*b ≤ D)
    (hm : 0 ≤ M) (incidence : P^2 ≤ 2*M*b^2) :
    225*P^2 ≤ 8*D^2*M := by
  have e : ((15/2)*b)^2 ≤ D^2 := by
    nlinarith [mul_self_le_mul_self (by linarith : 0 ≤ (15/2)*b) hd]
  linarith [mul_le_mul_of_nonneg_right e hm]

/-- Sign condition for the sine coefficients after integration by parts. -/
theorem dual_sign (c derivative error : ℝ) (hc : 0 ≤ c) (hc' : c ≤ 1/2)
    (hd : c*(1-c^2)*(1-c^2/2) ≤ derivative) (he : error ≤ c-derivative) :
    0 ≤ derivative-error := by
  have hs : c^2 ≤ 1/4 := by nlinarith
  have h : (3/4:ℝ)*(7/8) ≤ (1-c^2)*(1-c^2/2) :=
    mul_le_mul (by linarith) (by linarith) (by norm_num) (by linarith)
  linarith [mul_le_mul_of_nonneg_left h hc]

end Stability
#print axioms Stability.dual
#print axioms Stability.minimum
#print axioms Stability.clipped
#print axioms Stability.support
#print axioms Stability.selector
#print axioms Stability.angular
#print axioms Stability.floor_degree
#print axioms Stability.ratio
#print axioms Stability.dual_sign
