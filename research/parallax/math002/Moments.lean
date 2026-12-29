import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Finite moment argument. Weights need only be nonnegative. -/
namespace Coherence
open Finset
variable {X I : Type} [Fintype X]

def moment (p h : X → ℝ) (k : ℕ) := ∑ x, p x * |h x| ^ k
def dot (p a h : X → ℝ) := ∑ x, p x * (a x * h x)

lemma moment_nn {p : X → ℝ} (hp : ∀ x, 0 ≤ p x) (h : X → ℝ) (k : ℕ) :
    0 ≤ moment p h k :=
  sum_nonneg fun x _ => mul_nonneg (hp x) (pow_nonneg (abs_nonneg _) _)

lemma cs {p : X → ℝ} (hp : ∀ x, 0 ≤ p x) (a h : X → ℝ) :
    dot p a h ^ 2 ≤ moment p a 2 * moment p h 2 := by
  apply sum_sq_le_sum_mul_sum_of_sq_eq_mul
  · exact fun x _ => mul_nonneg (hp x) (sq_nonneg _)
  · exact fun x _ => mul_nonneg (hp x) (sq_nonneg _)
  · intro x _
    rw [sq_abs, sq_abs]
    ring

lemma interpolate {p : X → ℝ} (hp : ∀ x, 0 ≤ p x) (h : X → ℝ)
    {K : ℝ} (hk : moment p h 4 ≤ K * moment p h 2 ^ 2) :
    moment p h 2 ≤ K * moment p h 1 ^ 2 := by
  have mid (a b c : ℕ) (eq : a+a = b+c) :
      moment p h a ^ 2 ≤ moment p h b * moment p h c := by
    apply sum_sq_le_sum_mul_sum_of_sq_eq_mul
    · exact fun x _ => mul_nonneg (hp x) (pow_nonneg (abs_nonneg _) _)
    · exact fun x _ => mul_nonneg (hp x) (pow_nonneg (abs_nonneg _) _)
    · intro x _
      rw [mul_pow, sq (|h x| ^ a), ← pow_add, eq, pow_add]
      ring
  rcases (moment_nn hp h 2).eq_or_lt with z | pos
  · have zero : moment p h 1 = 0 := by
      have hz := mid 1 0 2 rfl
      rw [← z, mul_zero] at hz
      exact le_antisymm (le_of_sq_le_sq (by simpa using hz) le_rfl) (moment_nn hp h 1)
    rw [← z, zero]
    simp
  apply le_of_mul_le_mul_right _ (pow_pos pos 3)
  calc
    _ = (moment p h 2 ^ 2)^2 := by ring
    _ ≤ (moment p h 1 * moment p h 3)^2 :=
        pow_le_pow_left₀ (sq_nonneg _) (mid 2 1 3 rfl) _
    _ ≤ moment p h 1 ^ 2 * (moment p h 2 * (K * moment p h 2 ^ 2)) := by
        rw [mul_pow]
        exact mul_le_mul_of_nonneg_left ((mid 3 2 4 rfl).trans
          (mul_le_mul_of_nonneg_left hk pos.le)) (sq_nonneg _)
    _ = _ := by ring

lemma aggregate (s : Finset I) (w L : I → ℝ) (hL : ∀ i, 0 ≤ L i)
    {C : ℝ} (hc : 0 ≤ C) (diag : ∀ i ∈ s, w i ^ 2 ≤ C * L i ^ 2) :
    (∑ i ∈ s, w i)^2 ≤ C * (∑ i ∈ s, L i)^2 := by
  rw [sq, sq, sum_mul, sum_mul, mul_sum]
  refine sum_le_sum fun i hi => ?_
  rw [mul_sum, mul_sum, mul_sum]
  refine sum_le_sum fun j hj => ?_
  apply le_of_sq_le_sq _ (mul_nonneg hc (mul_nonneg (hL i) (hL j)))
  rw [mul_pow]
  exact (mul_le_mul (diag i hi) (diag j hj) (sq_nonneg _)
    (mul_nonneg hc (sq_nonneg _))).trans_eq (by ring)

/-- s can be just the coordinates with low fourth moments. -/
theorem captured (s : Finset I) (p : X → ℝ) (hp : ∀ x, 0 ≤ p x)
    (D H : I → X → ℝ) {K M B : ℝ} (hk : 0 ≤ K) (hm : 0 ≤ M)
    (influence : ∀ i ∈ s, moment p (D i) 2 ≤ M)
    (fourth : ∀ i ∈ s, moment p (H i) 4 ≤ K * moment p (H i) 2 ^ 2)
    (budget : ∑ i ∈ s, moment p (H i) 1 ≤ B) :
    (∑ i ∈ s, dot p (D i) (H i))^2 ≤ M * K * B^2 := by
  have hL (i : I) := moment_nn hp (H i) 1
  refine (aggregate s _ (fun i => moment p (H i) 1) hL (mul_nonneg hm hk) ?_).trans
    (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (sum_nonneg fun i _ => hL i)
      budget _) (mul_nonneg hm hk))
  intro i hi
  rw [mul_assoc]
  exact (cs hp _ _).trans (mul_le_mul (influence i hi)
    (interpolate hp _ (fourth i hi)) (moment_nn hp _ _) hm)

end Coherence
#print axioms Coherence.captured
