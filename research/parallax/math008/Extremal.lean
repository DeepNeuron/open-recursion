import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Extremal
open Finset
variable {I S : Type}

/-- The contact average is a norm-one test given a probability vector
and signed responses bounded by one. -/
theorem contact (s : Finset S) (q y : S → ℝ)
    (nn : ∀ j ∈ s, 0 ≤ q j) (prob : ∑ j ∈ s, q j = 1)
    (bound : ∀ j ∈ s, y j ≤ 1) :
    ∑ j ∈ s, q j * y j ≤ 1 := by
  calc
    _ ≤ ∑ j ∈ s, q j * 1 :=
      sum_le_sum fun j hj => mul_le_mul_of_nonneg_left (bound j hj) (nn j hj)
    _ = 1 := by simpa using prob

/-- q_i = V p_i / M. X_ij is the mask incidence. -/
theorem load (s : Finset S) (u : Finset I) (q : I → ℝ)
    (X : I → S → ℝ) (a w : S → ℝ)
    (col : ∀ j ∈ s, a j = ∑ i ∈ u, q i * X i j) :
    ∑ j ∈ s, w j * a j = ∑ i ∈ u, q i * ∑ j ∈ s, w j * X i j := by
  simp_rw [mul_sum]
  rw [sum_comm]
  refine sum_congr rfl fun j hj => ?_
  rw [col j hj, mul_sum]
  exact sum_congr rfl fun i _ => by ring

/-- First moment using support on the maximum-influence coordinates. -/
theorem first (s : Finset S) (u : Finset I) (q : I → ℝ)
    (X : I → S → ℝ) (a w : S → ℝ) (V M : ℝ)
    (col : ∀ j ∈ s, a j = ∑ i ∈ u, q i * X i j)
    (rows : ∀ i ∈ u, ∑ j ∈ s, w j * X i j = M)
    (norm : (∑ i ∈ u, q i)*M = V) :
    ∑ j ∈ s, w j * a j = V := by
  rw [load s u q X a w col, ← norm, sum_mul]
  exact sum_congr rfl fun i hi => by rw [rows i hi]

/-- The sign-flip comparison implies the overlap bound row by row. -/
theorem flip (V R C : ℝ) (test : V - 2*(2*R-C) ≤ V) : C ≤ 2*R := by
  linarith

/-- Aggregate the overlap bounds to control the second moment. -/
theorem second (s : Finset S) (u : Finset I) (q : I → ℝ)
    (X : I → S → ℝ) (a w : S → ℝ) (V M : ℝ)
    (col : ∀ j ∈ s, a j = ∑ i ∈ u, q i * X i j)
    (nn : ∀ i ∈ u, 0 ≤ q i)
    (rows : ∀ i ∈ u, ∑ j ∈ s, w j * a j * X i j ≤ 2*M)
    (norm : (∑ i ∈ u, q i)*M = V) :
    ∑ j ∈ s, w j * (a j)^2 ≤ 2*V := by
  calc
    _ = ∑ j ∈ s, (w j * a j) * a j := sum_congr rfl fun _ _ => by ring
    _ = _ := load s u q X a (fun j => w j * a j) col
    _ ≤ ∑ i ∈ u, q i * (2*M) :=
      sum_le_sum fun i hi => mul_le_mul_of_nonneg_left (rows i hi) (nn i hi)
    _ = _ := by rw [← sum_mul, ← norm]; ring

/-- The diagonal term bounds each active coordinate's probability. -/
theorem atom (V M p C : ℝ) (hm : 0 < M)
    (diag : (V*p)*M ≤ M*C) (cap : C ≤ 2*M) :
    V*p ≤ 2*M := by
  apply le_trans _ cap
  exact le_of_mul_le_mul_right (by rwa [mul_comm C M]) hm

/-- A coordinate set carrying the price distribution hits at least half
the mass, using Cauchy on the hit masks only. -/
theorem cover (s : Finset S) (a w : S → ℝ) (V : ℝ) (hv : 0 < V)
    (nn : ∀ j ∈ s, 0 ≤ w j)
    (h1 : ∑ j ∈ s, w j * a j = V)
    (h2 : ∑ j ∈ s, w j * (a j)^2 ≤ 2*V) :
    V ≤ 2 * ∑ j ∈ s, w j := by
  have cs : (∑ j ∈ s, w j * a j)^2 ≤
      (∑ j ∈ s, w j) * (∑ j ∈ s, w j * (a j)^2) :=
    sum_sq_le_sum_mul_sum_of_sq_eq_mul s nn
      (fun j hj => mul_nonneg (nn j hj) (sq_nonneg _)) (fun _ _ => by ring)
  rw [h1] at cs
  apply le_of_mul_le_mul_right _ hv
  linarith [cs.trans (mul_le_mul_of_nonneg_left h2 (sum_nonneg nn))]

/-- Weighted Cauchy for the MATH-007 score.
y is the fraction captured on a mask and a the normalized load. -/
theorem score (s : Finset S) (a w y : S → ℝ) (V r : ℝ)
    (hv : 0 < V) (hr : 0 < r)
    (ha : ∀ j ∈ s, 0 ≤ a j) (hw : ∀ j ∈ s, 0 ≤ w j)
    (hy : ∀ j ∈ s, 0 ≤ y j)
    (eq : ∀ j ∈ s, y j * (1+r*a j) = r*a j)
    (h1 : ∑ j ∈ s, w j * a j = V)
    (h2 : ∑ j ∈ s, w j * (a j)^2 ≤ 2*V) :
    r*V ≤ (1+2*r) * ∑ j ∈ s, w j * y j := by
  let b := fun j => w j * (r*a j) * (1+r*a j)
  have nn (j : S) (hj : j ∈ s) : 0 ≤ b j :=
    mul_nonneg (mul_nonneg (hw j hj) (mul_nonneg hr.le (ha j hj)))
      (add_nonneg zero_le_one (mul_nonneg hr.le (ha j hj)))
  have cap : ∑ j ∈ s, b j ≤ (1+2*r)*(r*V) := by
    calc
      _ = r*(∑ j ∈ s, w j * a j) + r^2*(∑ j ∈ s, w j * (a j)^2) := by
        rw [mul_sum, mul_sum, ← sum_add_distrib]
        exact sum_congr rfl fun j _ => by unfold b; ring
      _ ≤ _ := by rw [h1]; linarith [mul_le_mul_of_nonneg_left h2 (sq_nonneg r)]
  have pos (j : S) (hj : j ∈ s) := mul_nonneg (hw j hj) (hy j hj)
  have cs : (∑ j ∈ s, r*(w j * a j))^2 ≤
      (∑ j ∈ s, w j * y j) * (∑ j ∈ s, b j) := by
    refine sum_sq_le_sum_mul_sum_of_sq_eq_mul s pos nn ?_
    intro j hj
    unfold b
    calc
      _ = (w j)^2 * (r*a j) * (y j * (1+r*a j)) := by rw [eq j hj]; ring
      _ = _ := by ring
  rw [← mul_sum, h1] at cs
  apply le_of_mul_le_mul_right _ (mul_pos hr hv)
  linarith [cs.trans (mul_le_mul_of_nonneg_left cap (sum_nonneg pos))]

/-- Contradiction between a negative contact response and the positive
response required for the sign mean in the odd-wave family. -/
theorem meanTest (V T c : ℝ) (hv : 0 < V) (ht : V ≤ T) (hc : 0 < c) :
    0 < c*(2*T-V) := mul_pos hc (by linarith)

/-- Increasing both variance and total influence by z reduces T/V². -/
theorem tilt (V T z : ℝ) (hv : 0 < V) (ht : V ≤ T) (hz : 0 < z) :
    (T+z)*V^2 < T*(V+z)^2 := by
  have hp : 0 < T := lt_of_lt_of_le hv ht
  linarith [mul_pos (mul_pos hz hv) (show 0 < 2*T-V by linarith),
    mul_pos hp (sq_pos_of_pos hz)]

/-- With all linear terms zero, even equality in the proposed
second-order threshold forces strict improvement at fourth order. -/
theorem escape (V M U W : ℝ) (hv : 0 < V) (hm : 0 < M) (hw : 0 < W)
    (hc : V*U ≤ 2*M*W) :
    (M+U)*V^2 < M*(V+W)^2 := by
  linarith [mul_le_mul_of_nonneg_right hc hv.le, mul_pos hm (sq_pos_of_pos hw)]

/-- Two block signs, and a crossed sign w. -/
theorem pair (u v w t : ℝ) (hu : u = 1 ∨ u = -1)
    (hv : v = 1 ∨ v = -1) (hw : w = 1 ∨ w = -1)
    (lo : -1 ≤ t) (hi : t ≤ 1) :
    let z := u+v+t*w*(1-u*v)
    (-2 ≤ z ∧ z ≤ 2) ∧ (u = v → z = u+v) := by
  rcases hu with h|h <;> rcases hv with k|k <;> rcases hw with l|l <;>
    rw [h, k, l] <;> dsimp <;> refine ⟨⟨?_, ?_⟩, ?_⟩ <;>
    first | linarith | intro he; linarith

/-- m² M = m V = 1+t² for the paired family. -/
theorem pairedRatio (m M V t : ℝ) (hm : 0 < m)
    (hi : m^2*M = 1+t^2) (hv : m*V = 1+t^2) :
    (1+t^2)*M = V^2 := by
  apply mul_left_cancel₀ (pow_ne_zero 2 hm.ne')
  calc
    _ = (1+t^2)*(m^2*M) := by ring
    _ = _ := by rw [hi, ← hv]; ring

/-- For a box vertex in a contact-null coefficient space,
k ≤ W comes from saturated coordinates and U ≤ delta from overlap.
The trivial kernel case also gives the strict bound. -/
theorem rankBound (V M k W U delta : ℝ) (hv : 0 < V) (hm : 0 < M)
    (hd : 0 < delta)
    (certificate : k = 0 ∨ (k ≤ W ∧ U ≤ delta ∧ 2*M*W < V*U)) :
    2*M*k < V*delta := by
  rcases certificate with h|⟨hk, hu, h⟩
  · rw [h, mul_zero]
    exact mul_pos hv hd
  · exact lt_of_le_of_lt (mul_le_mul_of_nonneg_left hk
      (mul_pos (by norm_num : (0:ℝ) < 2) hm).le)
      (lt_of_lt_of_le h (mul_le_mul_of_nonneg_left hu hv.le))
end Extremal
#print axioms Extremal.contact
#print axioms Extremal.load
#print axioms Extremal.first
#print axioms Extremal.flip
#print axioms Extremal.second
#print axioms Extremal.atom
#print axioms Extremal.cover
#print axioms Extremal.score
#print axioms Extremal.meanTest
#print axioms Extremal.tilt
#print axioms Extremal.escape
#print axioms Extremal.pair
#print axioms Extremal.pairedRatio
#print axioms Extremal.rankBound
