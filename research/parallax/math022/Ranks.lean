import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Ranks
open Finset
variable {I : Type}

/-- The edge derivative of the change between two control settings. -/
theorem edge (a b c d : ℝ) :
    (((a-b)-(c-d))/2)^2 ≤ ((a-c)^2+(b-d)^2)/2 := by
  nlinarith [sq_nonneg (a-c+(b-d))]

/-- Compare two vectors of data derivatives using counting measure.
Use a common normalization in all three sums. -/
theorem transfer (s : Finset I) (u v : I → ℝ) (x y z : ℝ)
    (hu : ∑ i ∈ s, (u i)^2 = x^2) (hv : ∑ i ∈ s, (v i)^2 = y^2)
    (he : ∑ i ∈ s, (u i-v i)^2 ≤ z^2) (hy : 0 ≤ y) (hz : 0 ≤ z) :
    x ≤ y+z := by
  have hc := sum_mul_sq_le_sq_mul_sq s v (fun i => u i-v i)
  rw [hv] at hc
  have hh := mul_le_mul_of_nonneg_left he (sq_nonneg y)
  have h : (∑ i ∈ s, v i*(u i-v i)) ≤ y*z := by
    by_contra! hbad
    have hh' := mul_self_lt_mul_self (mul_nonneg hy hz) hbad
    nlinarith [hc.trans hh]
  have ex : (∑ i ∈ s, (u i)^2) = (∑ i ∈ s, (v i)^2) +
      2*(∑ i ∈ s, v i*(u i-v i)) + ∑ i ∈ s, (u i-v i)^2 := by
    rw [mul_sum, ← sum_add_distrib, ← sum_add_distrib]
    exact sum_congr rfl fun i _ => by ring
  rw [hu, hv] at ex
  by_contra! hbad
  nlinarith [mul_self_lt_mul_self (add_nonneg hy hz) hbad]

theorem propagate (a : ℕ → ℝ) (z m : ℝ) (n : ℕ)
    (root : z ≤ a 0 + 3*m)
    (step : ∀ i < n, a i ≤ a (i+1) + 3*m) :
    z ≤ a n + 3*((n:ℝ)+1)*m := by
  induction n with
  | zero => simpa using root
  | succ n ih =>
    rw [Nat.cast_succ]
    linarith [ih fun i hi => step i (by omega), step n (by omega)]

theorem dyadic (n : ℕ) : (n:ℝ)+2 ≤ 2*(2:ℝ)^n := by
  induction n with
  | zero => norm_num
  | succ n ih =>
    rw [pow_succ, Nat.cast_succ]
    linarith [Nat.cast_nonneg (α := ℝ) n]

/-- Choose the first useful rank without a logarithm or division by m. -/
theorem envelope (z m A : ℝ) (t : ℕ)
    (hz : 0 ≤ z) (hm : 0 ≤ m) (ha : z ≤ A)
    (cap : z ≤ 6*((t:ℝ)+2)*m)
    (est : ∀ j ≤ t, z*(2:ℝ)^j ≤ A+3*((j:ℝ)+1)*m*2^j) :
    z^2 ≤ 24*m*A := by
  induction t with
  | zero =>
    simp at cap
    have h := mul_le_mul (show z ≤ 24*m by linarith) ha hz
      (show (0:ℝ) ≤ 24*m by linarith)
    linarith
  | succ t ih =>
    by_cases small : z ≤ 6*((t:ℝ)+2)*m
    · exact ih small fun j hj => est j (by omega)
    · have h := est (t+1) (le_refl _)
      have big : 6*(((t+1:ℕ):ℝ)+1)*m ≤ z := by
        rw [Nat.cast_succ]; linarith
      have p := pow_pos (by norm_num : (0:ℝ) < 2) (t+1)
      have h1 : z*2^(t+1) ≤ 2*A := by
        linarith [mul_le_mul_of_nonneg_right big p.le]
      have h2 : z ≤ 12*m*2^(t+1) := by
        linarith [mul_le_mul_of_nonneg_right (dyadic (t+1)) hm]
      have hh := mul_le_mul_of_nonneg_left h1 hm
      linarith [mul_le_mul_of_nonneg_left h2 hz]

theorem score_bound (D q d z m A : ℝ)
    (hq : 0 ≤ q) (score : D = 2*q*z^2) (scale : q*A = 256*d)
    (bound : z^2 ≤ 24*m*A) : D ≤ 12288*d*m := by
  linarith [mul_le_mul_of_nonneg_left bound hq, congrArg (fun x => m*x) scale]

theorem song_yue (D V eta d m M : ℝ)
    (he : 0 ≤ eta*V) (loop : eta*V ≤ D) (hm : M = m^2)
    (score : D ≤ 12288*d*m) :
    eta^2*V^2 ≤ 12288^2*d^2*M := by
  rw [hm]
  nlinarith [mul_self_le_mul_self he (loop.trans score)]

end Ranks

#print axioms Ranks.edge
#print axioms Ranks.transfer
#print axioms Ranks.propagate
#print axioms Ranks.dyadic
#print axioms Ranks.envelope
#print axioms Ranks.score_bound
#print axioms Ranks.song_yue
