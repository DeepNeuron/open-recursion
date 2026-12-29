import Mathlib.Tactic.NormNum
import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Orbit
open Finset
variable {I B : Type}

/-- w is orbit mass, m is its contribution to influence and
r is its contribution to the squared tensor row norm.
n = block cardinality, a = multiplicity, H = ordered count after fixing
one index, c = j * j!, p = coefficient squared times the multi-factorial. -/
theorem counting (w m r n a H c p G : ℝ) (hn : 0 < n)
    (hw : w*n*H = p) (hm : m*n = a*w)
    (hr : r*c = a*p) (hg : G^2 = a^2*H) :
    (w*G)^2 = m*(c*r) := by
  apply mul_left_cancel₀ hn.ne'
  calc
    _ = n*w^2*G^2 := by ring
    _ = (a*w)*(a*(w*n*H)) := by rw [hg]; ring
    _ = _ := by rw [hw, ← hr, ← hm]; ring

theorem level (s : Finset B) (t : B → Finset I)
    (w G m r : B → I → ℝ) (R : B → ℝ) (M C : ℝ)
    (hm : ∀ b ∈ s, ∀ i ∈ t b, 0 ≤ m b i)
    (hr : ∀ b ∈ s, ∀ i ∈ t b, 0 ≤ r b i)
    (eq : ∀ b ∈ s, ∀ i ∈ t b,
      (w b i * G b i)^2 = m b i * (C*r b i))
    (limit : ∀ b ∈ s, ∑ i ∈ t b, m b i ≤ M)
    (row : ∀ b ∈ s, ∑ i ∈ t b, r b i ≤ (R b)^2)
    (nn : ∀ b ∈ s, 0 ≤ R b) (posM : 0 ≤ M) (posC : 0 ≤ C) :
    (∑ b ∈ s, ∑ i ∈ t b, w b i * G b i)^2 ≤ (M*C)*(∑ b ∈ s, R b)^2 := by
  let v := fun b => ∑ i ∈ t b, w b i * G b i
  have diag (b : B) (hb : b ∈ s) : (v b)^2 ≤ M*C*(R b)^2 := by
    change (∑ i ∈ t b, w b i * G b i)^2 ≤ _
    calc
      _ ≤ (∑ i ∈ t b, m b i) * ∑ i ∈ t b, C*r b i := by
        apply sum_sq_le_sum_mul_sum_of_sq_eq_mul
        · exact hm b hb
        · exact fun i hi => mul_nonneg posC (hr b hb i hi)
        · exact eq b hb
      _ ≤ M * (C*(R b)^2) := by
        rw [← mul_sum]
        exact mul_le_mul (limit b hb)
          (mul_le_mul_of_nonneg_left (row b hb) posC)
          (mul_nonneg posC (sum_nonneg (hr b hb))) posM
      _ = _ := by ring
  change (∑ b ∈ s, v b)^2 ≤ _
  rw [sq, sq, sum_mul, sum_mul, mul_sum]
  refine sum_le_sum fun b hb => ?_
  rw [mul_sum, mul_sum, mul_sum]
  refine sum_le_sum fun a ha => ?_
  apply le_of_sq_le_sq _ (mul_nonneg (mul_nonneg posM posC) (mul_nonneg (nn b hb) (nn a ha)))
  rw [mul_pow]
  exact (mul_le_mul (diag b hb) (diag a ha) (sq_nonneg _)
    (mul_nonneg (mul_nonneg posM posC) (sq_nonneg _))).trans_eq (by ring)

/-- Transfer a score to the original maximum influence. -/
theorem transfer (W D L ell M : ℝ) (h : W^2 ≤ 4*D^2*L) (hl : L ≤ ell*M) :
    W^2 ≤ 4*(ell*D^2)*M := by
  exact h.trans ((mul_le_mul_of_nonneg_left hl (by nlinarith : 0 ≤ 4*D^2)).trans_eq
    (by ring))

private theorem two (k : ℕ) : (k:ℝ)+1 ≤ 2^k := by
  induction k with
  | zero => norm_num
  | succ k ih =>
    rw [pow_succ, Nat.cast_succ]
    linarith [Nat.cast_nonneg (α := ℝ) k]

/-- k = j - 1. A = squared orbit factor, B = k!, N = input count.
The root x can also be rounded down. -/
theorem weight (k : ℕ) (A B N D q x : ℝ) (hA : A ≤ ((k:ℝ)+1)^2*N^k)
    (hB : B ≤ D^k) (b : 0 ≤ B) (n : 0 ≤ N) (d : 0 ≤ D) (p : 0 ≤ q)
    (size : N*D ≤ (12*D*q)^2) (root : x^2 ≤ A*B) :
    x ≤ (12*D)^k*(2*q)^k := by
  have u : 0 ≤ 12*D := mul_nonneg (by norm_num) d
  have v : 0 ≤ 2*q := mul_nonneg (by norm_num) p
  apply le_of_sq_le_sq _ (mul_nonneg (pow_nonneg u _) (pow_nonneg v _))
  calc
    x^2 ≤ A*B := root
    _ ≤ (((k:ℝ)+1)^2*N^k)*D^k :=
      mul_le_mul hA hB b (mul_nonneg (sq_nonneg _) (pow_nonneg n _))
    _ = ((k:ℝ)+1)^2*(N*D)^k := by rw [mul_pow, mul_assoc]
    _ ≤ (2^k:ℝ)^2*((12*D*q)^2)^k := by
      apply mul_le_mul _ (pow_le_pow_left₀ (mul_nonneg n d) size k)
        (pow_nonneg (mul_nonneg n d) _) (sq_nonneg _)
      exact pow_le_pow_left₀ (by linarith [Nat.cast_nonneg (α := ℝ) k]) (two k) 2
    _ = _ := by rw [← pow_mul (12*D*q) 2 k, mul_comm 2 k, pow_mul]; simp only [mul_pow]; ring

/-- Splitting a uniform affine cube on a pivot gives the two branches. -/
theorem splitMoment (s : Finset I) (w : I → ℕ) (q : ℝ) :
    (∑ i ∈ s, (q^(w i) + q^(w i+1))) = (∑ i ∈ s, q^(w i)) * (1+q) := by
  simp only [pow_succ, sum_add_distrib, ← sum_mul, mul_add, mul_one]

/-- Iterate the normalized pivot recurrence. -/
theorem moment (a : ℕ → ℝ) (q : ℝ) (init : a 0 = 1)
    (step : ∀ k, a (k+1) = a k * (1+q) / 2) (k : ℕ) :
    a k = ((1+q)/2)^k := by
  induction k with
  | zero => simpa using init
  | succ k ih => rw [step, ih, pow_succ]; ring

/-- Mix cosets with positive weights. The bound only needs their least dimension. -/
theorem aggregate (s : Finset I) (v : I → ℝ) (m : I → ℕ) (k : ℕ)
    (p q : ℝ) (hq : 0 ≤ q) (hq' : q ≤ 1)
    (hv : ∀ i ∈ s, 0 ≤ v i) (hm : ∀ i ∈ s, k ≤ m i)
    (W : ℝ) (hw : p*W ≤ ∑ i ∈ s, v i * q^(m i)) :
    p*W ≤ (∑ i ∈ s, v i) * q^k := by
  rw [sum_mul]
  exact hw.trans (sum_le_sum fun i hi => mul_le_mul_of_nonneg_left
    (pow_le_pow_of_le_one hq hq' (hm i hi)) (hv i hi))

/-- Every pivot projection is a bijection onto a full binary cube.
Here T carries the pivot weights, and hmoment is their normalized sum.
The sum on the full masks is no larger for 0 < p ≤ 1. -/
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

/-- A low-rank witness uses a set of raw pivot positions hitting each
chosen nonempty mask. Charge its mass once, even if several pivots hit it. -/
theorem cover (s : Finset I) (t : Finset B) (charge : I → B → ℝ)
    (mass : I → ℝ) (M : ℝ)
    (hit : ∀ i ∈ s, mass i ≤ ∑ b ∈ t, charge i b)
    (cap : ∀ b ∈ t, ∑ i ∈ s, charge i b ≤ M) :
    ∑ i ∈ s, mass i ≤ (t.card:ℝ)*M := by
  calc
    _ ≤ ∑ i ∈ s, ∑ b ∈ t, charge i b := sum_le_sum hit
    _ = ∑ b ∈ t, ∑ i ∈ s, charge i b := sum_comm
    _ ≤ ∑ _b ∈ t, M := sum_le_sum cap
    _ = _ := by simp
end Orbit
#print axioms Orbit.counting
#print axioms Orbit.level
#print axioms Orbit.transfer
#print axioms Orbit.weight
#print axioms Orbit.splitMoment
#print axioms Orbit.moment
#print axioms Orbit.aggregate
#print axioms Orbit.pivot
#print axioms Orbit.cover
