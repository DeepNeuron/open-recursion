import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Adaptive
open Finset
variable {S I : Type}

def energy (s : Finset S) (a : S → ℝ) : ℝ := ∑ j ∈ s, a j ^ 2
def cross (s : Finset S) (a b : S → ℝ) : ℝ := ∑ j ∈ s, a j * b j
def price (s : Finset S) (t a : S → ℝ) : ℝ := ∑ j ∈ s, t j * a j ^ 2
def loss (s : Finset S) (a b : S → ℝ) : ℝ := ∑ j ∈ s, (a j - b j)^2

/-- q_i is the actual allocation, summing to L. The incidence rows are r. -/
theorem budget (s : Finset S) (u : Finset I) (q : I → ℝ) (r : I → S → ℝ)
    (t a : S → ℝ) (L M : ℝ) (hq : ∀ i ∈ u, 0 ≤ q i)
    (cost : ∑ i ∈ u, q i = L)
    (load : ∀ j ∈ s, t j = ∑ i ∈ u, q i * r i j)
    (limit : ∀ i ∈ u, price s (r i) a ≤ M) :
    price s t a ≤ L*M := by
  unfold price at *
  rw [← cost, sum_mul]
  calc
    _ = ∑ j ∈ s, ∑ i ∈ u, q i * (r i j * a j ^ 2) := by
      refine sum_congr rfl fun j hj => ?_
      rw [load j hj, sum_mul]
      exact sum_congr rfl fun i _ => mul_assoc _ _ _
    _ = ∑ i ∈ u, ∑ j ∈ s, q i * (r i j * a j ^ 2) := sum_comm
    _ ≤ _ := by
      refine sum_le_sum fun i hi => ?_
      rw [← mul_sum]
      exact mul_le_mul_of_nonneg_left (limit i hi) (hq i hi)

/-- b is the filtered spectrum. The identity keeps the exact duality gap. -/
theorem square (s : Finset S) (a b c t : S → ℝ)
    (h : ∀ j ∈ s, a j = (1+t j)*b j) :
    loss s a c + price s t c = energy s a - cross s a b +
      ∑ j ∈ s, (1+t j)*(c j - b j)^2 := by
  unfold loss price energy cross
  rw [← sum_add_distrib, ← sum_sub_distrib, ← sum_add_distrib]
  exact sum_congr rfl fun j hj => by rw [h j hj]; ring

/-- Any competitor c bounds the score of every feasible allocation. -/
theorem dual (s : Finset S) (a b c t : S → ℝ) (L M : ℝ)
    (h : ∀ j ∈ s, a j = (1+t j)*b j) (pos : ∀ j ∈ s, 0 ≤ t j)
    (cap : price s t c ≤ L*M) :
    energy s a - cross s a b ≤ loss s a c + L*M := by
  have nn : 0 ≤ ∑ j ∈ s, (1+t j)*(c j - b j)^2 :=
    sum_nonneg fun j hj => mul_nonneg (by linarith [pos j hj]) (sq_nonneg _)
  linarith [square s a b c t h]

theorem gap (s : Finset S) (a b t : S → ℝ) (B : ℝ)
    (h : ∀ j ∈ s, a j = (1+t j)*b j) :
    loss s a b + B - (energy s a - cross s a b) = B - price s t b := by
  have he := square s a b b t h
  simp only [sub_self, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true,
    zero_pow, mul_zero, sum_const_zero, add_zero] at he
  linarith

theorem balance (s : Finset S) (a b t : S → ℝ)
    (h : ∀ j ∈ s, a j = (1+t j)*b j) :
    cross s a b = energy s b + price s t b := by
  unfold cross energy price
  rw [← sum_add_distrib]
  exact sum_congr rfl fun j hj => by rw [h j hj]; ring

/-- V times the score is at most the residual covariance times L M. -/
theorem influence (s : Finset S) (a b t : S → ℝ) (L M : ℝ)
    (h : ∀ j ∈ s, a j = (1+t j)*b j) (pos : ∀ j ∈ s, 0 ≤ t j)
    (cap : price s t a ≤ L*M) :
    energy s a * (energy s a - cross s a b) ≤ cross s a b * (L*M) := by
  have nn (j : S) (hj : j ∈ s) : 0 ≤ a j * b j := by
    rw [h j hj, mul_assoc, ← sq]
    exact mul_nonneg (by linarith [pos j hj]) (sq_nonneg _)
  have cs : (energy s a)^2 ≤ cross s a b * (energy s a + price s t a) := by
    unfold energy cross price
    rw [← sum_add_distrib]
    refine sum_sq_le_sum_mul_sum_of_sq_eq_mul s nn (fun j hj =>
      add_nonneg (sq_nonneg _) (mul_nonneg (pos j hj) (sq_nonneg _))) ?_
    exact fun j hj => by rw [h j hj]; ring
  have nn' : 0 ≤ cross s a b := sum_nonneg nn
  linarith [mul_le_mul_of_nonneg_left cap nn']

theorem retained (s : Finset S) (a b : S → ℝ) :
    (cross s a b)^2 ≤ energy s a * energy s b :=
  sum_mul_sq_le_sq_mul_sq s a b

/-- u is covariance / V, z is filtered variance / V, m = L M(g)/V,
e is the normalized duality gap. At scale L=d²/V, m/z² is the new ratio. -/
theorem transfer (u z m e : ℝ) (hu : u^2 ≤ z) (hm : m = u-z+e) (hn : 0 ≤ m) :
    m*u^4 ≤ (u*(1-u)+e)*z^2 := by
  have h : u^4 ≤ z^2 := by
    have h' := pow_le_pow_left₀ (sq_nonneg u) hu 2
    exact (show u^4 = (u^2)^2 by ring).trans_le h'
  exact (mul_le_mul_of_nonneg_left h hn).trans
    (mul_le_mul_of_nonneg_right (by linarith : m ≤ u*(1-u)+e) (sq_nonneg _))

/-- A hit by k iid draws has at least the fractional response. -/
theorem rounding (x : ℝ) (h' : x ≤ 1) (k : ℕ) :
    (1-x)^k * (1+(k:ℝ)*x) ≤ 1 := by
  induction k with
  | zero => simp
  | succ k ih =>
    have hp : 0 ≤ (k:ℝ) := Nat.cast_nonneg _
    rw [pow_succ, Nat.cast_succ, mul_assoc]
    apply le_trans _ ih
    apply mul_le_mul_of_nonneg_left _ (pow_nonneg (sub_nonneg.mpr h') k)
    nlinarith [mul_nonneg hp (sq_nonneg x)]

theorem half (t : ℝ) (ht : 1 ≤ t) : 1+t ≤ 2*t := by linarith

/-- Per-mask estimates for a token of size h. The donor has load t+h
before the move, the recipient has load t. The finite difference divided
by h is y, with m and n the slopes at the two endpoints. -/
theorem endpoints (t h m n y : ℝ) (ht : 0 ≤ t) (hh : 0 ≤ h) (hy : 0 ≤ y)
    (hn : 0 ≤ n) (lo : (1+t)*m = (1+t+h)*y)
    (hi : (1+t+h)*n = (1+t)*y) :
    m ≤ (1+h)*y ∧ y ≤ (1+h)*n := by
  have pos : 0 < 1+t := by linarith
  constructor
  · apply le_of_mul_le_mul_left _ pos
    linarith [mul_nonneg (mul_nonneg ht hh) hy]
  · apply le_of_mul_le_mul_left _ pos
    linarith [mul_nonneg (mul_nonneg ht hh) hn]

/-- Add back the common part of the two influences after comparing
the disjoint gain and loss parts. -/
theorem exchange (A B C gain drop h : ℝ) (hc : 0 ≤ C) (hh : 0 ≤ h)
    (ha : A ≤ (1+h)*gain) (hb : drop ≤ (1+h)*B) (stall : gain ≤ drop) :
    A+C ≤ (1+h)^2*(B+C) := by
  have first := ha.trans (mul_le_mul_of_nonneg_left (stall.trans hb)
    (by linarith : 0 ≤ 1+h))
  have common := mul_le_mul_of_nonneg_right
    (show (1:ℝ) ≤ (1+h)^2 by nlinarith) hc
  linarith

/-- Summing the comparison over donors proves a relative bound even
when no exact continuous optimizer is exhibited. -/
theorem localBound (u : Finset I) (q v : I → ℝ) (M L J F E K : ℝ)
    (nn : ∀ i ∈ u, 0 ≤ q i) (total : ∑ i ∈ u, q i = L)
    (active : ∀ i ∈ u, 0 < q i → M ≤ K*v i)
    (hk : 1 ≤ K) (he : 0 ≤ E)
    (primal : J = E + ∑ i ∈ u, q i * v i) (dualCap : F ≤ E + L*M) :
    F ≤ K*J := by
  have hm : L*M ≤ K*(∑ i ∈ u, q i * v i) := by
    rw [← total, sum_mul, mul_sum]
    refine sum_le_sum fun i hi => ?_
    rcases (nn i hi).eq_or_lt with h | h
    · rw [← h]; simp
    · exact (mul_le_mul_of_nonneg_left (active i hi h) h.le).trans_eq (by ring)
  rw [primal]
  linarith [mul_le_mul_of_nonneg_right hk he]
end Adaptive
#print axioms Adaptive.budget
#print axioms Adaptive.square
#print axioms Adaptive.dual
#print axioms Adaptive.gap
#print axioms Adaptive.balance
#print axioms Adaptive.influence
#print axioms Adaptive.retained
#print axioms Adaptive.transfer
#print axioms Adaptive.rounding
#print axioms Adaptive.half
#print axioms Adaptive.endpoints
#print axioms Adaptive.exchange
#print axioms Adaptive.localBound
