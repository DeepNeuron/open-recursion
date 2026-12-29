import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Hidden
open Finset
variable {I J K L : Type}

/-- a,c come from one pair and b,d from the other. The product of
    the two selectors cancels in this expansion. -/
theorem cubic (x y u v s t : ℝ) :
    let a := (x+y+s*(x-y))/2
    let b := (u+v+t*(u-v))/2
    let c := (x+y-s*(x-y))/2
    let d := (u+v-t*(u-v))/2
    2*(a*d-b*c) = s*(x-y)*(u+v)-t*(x+y)*(u-v) := by
  dsimp
  ring

theorem odd (a b : ℝ) : (b-a)/2 = -((a-b)/2) := by ring

theorem retained (s : Finset I) (w : I → ℝ) (f : I → J → ℝ)
    (t : Finset J) (h : ∀ i ∈ s, 2*(∑ j ∈ t, f i j) = t.card*w i) :
    2*(∑ j ∈ t, ∑ i ∈ s, f i j) = t.card*(∑ i ∈ s, w i) := by
  rw [sum_comm, mul_sum, mul_sum]
  exact sum_congr rfl h

/-- Merge two factors at a fixed value of the common retained indices.
    Sum over all shared indices that disappear at this step. -/
theorem fiber (s : Finset I) (t : Finset J) (u : Finset K)
    (a : I → K → ℝ) (b : J → K → ℝ) :
    (∑ i ∈ s, ∑ j ∈ t, (∑ k ∈ u, a i k*b j k)^2) ≤
      (∑ i ∈ s, ∑ k ∈ u, (a i k)^2)*(∑ j ∈ t, ∑ k ∈ u, (b j k)^2) := by
  rw [sum_mul]
  apply sum_le_sum
  intro i _
  rw [mul_sum]
  exact sum_le_sum fun j _ => sum_mul_sq_le_sq_mul_sq u (a i) (b j)

/-- Shared indices still needed by other factors occur once in the output. -/
theorem contraction (s : Finset I) (t : Finset J) (u : Finset K) (p : Finset L)
    (a : L → I → K → ℝ) (b : L → J → K → ℝ) :
    (∑ l ∈ p, ∑ i ∈ s, ∑ j ∈ t, (∑ k ∈ u, a l i k*b l j k)^2) ≤
      (∑ l ∈ p, ∑ i ∈ s, ∑ k ∈ u, (a l i k)^2)*
      (∑ l ∈ p, ∑ j ∈ t, ∑ k ∈ u, (b l j k)^2) := by
  rw [sum_mul]
  apply sum_le_sum
  intro l hl
  apply (fiber s t u (a l) (b l)).trans
  apply mul_le_mul_of_nonneg_left
  · exact single_le_sum (f := fun v => ∑ j ∈ t, ∑ k ∈ u, (b v j k)^2)
      (fun _ _ => sum_nonneg fun _ _ => sum_nonneg fun _ _ => sq_nonneg _) hl
  · exact sum_nonneg fun _ _ => sum_nonneg fun _ _ => sq_nonneg _

theorem iterate (A : ℕ → ℝ) (init : A 0 ≤ 1)
    (step : ∀ i, 4*A (i+1) ≤ A i) (k : ℕ) : 4^k*A k ≤ 1 := by
  induction k with
  | zero => simpa using init
  | succ k ih =>
    rw [pow_succ, mul_assoc]
    exact (mul_le_mul_of_nonneg_left (step k) (pow_nonneg (by norm_num) k)).trans ih

theorem survive (k : ℕ) (p : ℝ) (h : 4^k*p^2 ≤ 1) : 2^k*p ≤ 1 := by
  have e : ((2:ℝ)^k*p)^2 ≤ 1 := by
    rw [mul_pow, ← pow_mul, Nat.mul_comm, pow_mul]
    norm_num
    exact h
  nlinarith

theorem anchor (s : Finset I) (w p q : I → ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i) (hp : ∀ i ∈ s, 8*p i ≤ q i) :
    8*(∑ i ∈ s, w i*p i) ≤ ∑ i ∈ s, w i*q i := by
  rw [mul_sum]
  apply sum_le_sum
  intro i hi
  rw [mul_left_comm]
  exact mul_le_mul_of_nonneg_left (hp i hi) (hw i hi)

theorem ratio (d D M m V W : ℝ) (hd : 0 ≤ D) (hm : 0 ≤ m)
    (hv : 0 ≤ V) (degree : D ≤ 9*d) (peak : 2*m ≤ M)
    (variance : V ≤ 2*W) :
    D^2*m*V^2 ≤ 162*(d^2*M)*W^2 := by
  calc
    _ ≤ (9*d)^2*(M/2)*(2*W)^2 := by
      apply mul_le_mul _ (by nlinarith [mul_self_le_mul_self hv variance]) (sq_nonneg _)
        (mul_nonneg (sq_nonneg _) (by linarith))
      exact mul_le_mul (by nlinarith [mul_self_le_mul_self hd degree]) (by linarith)
        hm (sq_nonneg _)
    _ = _ := by ring

theorem wave (V second fourth : ℝ) (h : second-fourth/3 ≤ V)
    (hs : 1/4 ≤ second) (hf : fourth ≤ 1/3) : 5/36 ≤ V := by linarith

end Hidden
#print axioms Hidden.cubic
#print axioms Hidden.odd
#print axioms Hidden.retained
#print axioms Hidden.fiber
#print axioms Hidden.contraction
#print axioms Hidden.iterate
#print axioms Hidden.survive
#print axioms Hidden.anchor
#print axioms Hidden.ratio
#print axioms Hidden.wave

namespace Hidden

/-- Pointwise error of the linear surrogate on the nonnegative half.
    The signed inequalities come from the sine addition and Taylor bounds. -/
theorem residual (f y z : ℝ) (hf : f ≤ y) (hy : y ≤ z)
    (hs : z-f ≤ z^3/6) : 36*(f-y)^2 ≤ z^6 := by
  have h : 6*(y-f) ≤ z^3 := by linarith
  nlinarith [mul_self_le_mul_self (by linarith : 0 ≤ 6*(y-f)) h]

theorem sixth (n : ℝ) (hn : 1 ≤ n) :
    15*n^3 - 30*n^2 + 16*n ≤ 15*n^3 := by
  nlinarith

/-- P is the squared norm of the low-degree projection. -/
theorem band (W P err sixthMoment : ℝ) (hw : 5/36 ≤ W)
    (fit : W-P ≤ err) (mse : 36*err ≤ sixthMoment)
    (moment : sixthMoment ≤ 5/9) : 8*W ≤ 9*P := by
  linarith

end Hidden
#print axioms Hidden.residual
#print axioms Hidden.sixth
#print axioms Hidden.band
