import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Intermittency
open Finset
variable {I J : Type}

/-- Multiply entries by square roots of sampling masses before
applying the finite Cauchy inequality. -/
theorem inner (s : Finset I) (a b : I → ℝ) (x y : ℝ)
    (hx : 0 ≤ x) (hy : 0 ≤ y)
    (h1 : ∑ i ∈ s, a i^2 ≤ x^2) (h2 : ∑ i ∈ s, b i^2 ≤ y^2) :
    ∑ i ∈ s, a i*b i ≤ x*y := by
  apply le_of_sq_le_sq _ (mul_nonneg hx hy)
  rw [mul_pow]
  exact (sum_mul_sq_le_sq_mul_sq s a b).trans
    (mul_le_mul h1 h2 (sum_nonneg fun _ _ => sq_nonneg _) (sq_nonneg _))

/-- Charge the peak on a rare set. w is the square root of point mass,
g the response, h its local projection, r the square root of rarity,
m a bound on row RMS. -/
theorem rare (s : Finset J) (w g h : J → ℝ) (r m P : ℝ)
    (hr : 0 ≤ r) (hm : 0 ≤ m) (hp : 0 ≤ P)
    (mass : ∑ j ∈ s, w j^2 ≤ r^2)
    (energy : ∑ j ∈ s, (w j*g j)^2 ≤ m^2)
    (peak : ∀ j ∈ s, (h j)^2 ≤ P^2) :
    ∑ j ∈ s, (w j*g j)*(w j*h j) ≤ m*(r*P) := by
  refine inner s (fun j => w j*g j) (fun j => w j*h j) m (r*P)
    hm (mul_nonneg hr hp) energy ?_
  calc
    _ ≤ ∑ j ∈ s, w j^2*P^2 := sum_le_sum fun j hj => by
      rw [mul_pow]
      exact mul_le_mul_of_nonneg_left (peak j hj) (sq_nonneg _)
    _ ≤ _ := by
      rw [← sum_mul, mul_pow]
      exact mul_le_mul_of_nonneg_right mass (sq_nonneg _)

/-- A coordinate price can be reused at most C times. -/
theorem congestion (rows : Finset I) (bits : Finset J)
    (P : I → ℝ) (p : J → ℝ) (a : I → J → ℝ) (C K : ℝ)
    (hc : 0 ≤ C) (hn : ∀ j ∈ bits, 0 ≤ p j)
    (price : ∀ i ∈ rows, P i ≤ ∑ j ∈ bits, a i j*p j)
    (load : ∀ j ∈ bits, ∑ i ∈ rows, a i j ≤ C)
    (budget : ∑ j ∈ bits, p j ≤ K) :
    ∑ i ∈ rows, P i ≤ C*K := by
  refine (sum_le_sum price).trans ?_
  rw [sum_comm]
  calc
    _ ≤ ∑ j ∈ bits, C*p j := sum_le_sum fun j hj => by
      rw [← sum_mul]
      exact mul_le_mul_of_nonneg_right (load j hj) (hn j hj)
    _ ≤ _ := by rw [← mul_sum]; exact mul_le_mul_of_nonneg_left budget hc

/-- The rare contributions are charged by peak, the remaining ones
by RMS. L is the norm of the projection, U the discarded norm. -/
theorem capture (rows : Finset I) (P a b : I → ℝ) (r m K U L : ℝ)
    (hr : 0 ≤ r) (hm : 0 ≤ m) (hu : 0 ≤ U) (hl : 0 ≤ L)
    (projection : L^2 ≤ ∑ i ∈ rows, (m*(r*P i) + a i*b i))
    (prices : ∑ i ∈ rows, P i ≤ K)
    (discard : ∑ i ∈ rows, a i^2 ≤ U^2)
    (retained : ∑ i ∈ rows, b i^2 ≤ L^2) :
    L^2 ≤ m*r*K + U*L := by
  rw [sum_add_distrib, ← mul_sum, ← mul_sum, ← mul_assoc] at projection
  exact projection.trans (add_le_add
    (mul_le_mul_of_nonneg_left prices (mul_nonneg hm hr))
    (inner rows a b U L hu hl discard retained))

/-- If U ≤ L/2, at least half the retained energy is paid by the peak term. -/
theorem half (L U cost : ℝ) (hl : 0 ≤ L)
    (h : L^2 ≤ cost + U*L) (small : 2*U ≤ L) :
    L^2 ≤ 2*cost := by
  linarith only [h, mul_le_mul_of_nonneg_right small hl]

/-- Normalize by variance and collect the Song–Yue ratio.
B contains any constant factor, including a possible loss of two. -/
theorem scale (V β B m r d R : ℝ) (hv : 0 < V) (hb : 0 ≤ β)
    (h : β*V ≤ B*m*r) (ratio : R*V^2 = d^2*m^2) :
    d^2*β^2 ≤ B^2*r^2*R := by
  apply le_of_mul_le_mul_right _ (pow_pos hv 2)
  have t := pow_le_pow_left₀ (mul_nonneg hb hv.le) h 2
  have a := mul_le_mul_of_nonneg_left t (sq_nonneg d)
  linarith only [a, congrArg (fun x : ℝ => B^2*r^2*x) ratio]

/-- Each outside fiber has size at least one. The exceptional fraction
is strictly below one quarter. -/
theorem bad_fibers (s : Finset I) (p N bad : I → ℝ)
    (nn : ∀ i ∈ s, 0 ≤ p i) (unit : ∑ i ∈ s, p i = 1)
    (excess : ∀ i ∈ s, bad i ≤ N i - 1)
    (small : 4*(∑ i ∈ s, p i*N i) < 5) :
    4*(∑ i ∈ s, p i*bad i) < 1 := by
  have h : ∑ i ∈ s, p i*bad i ≤ ∑ i ∈ s, p i*(N i-1) :=
    sum_le_sum fun i hi => mul_le_mul_of_nonneg_left (excess i hi) (nn i hi)
  simp only [mul_sub, mul_one, sum_sub_distrib, unit] at h
  linarith

/-- A first differing moment of order k ≥ 2 forces q=2^k sign
patterns on at least 1/q of the outside fibers. -/
theorem moment_gap (s : Finset I) (p N hit : I → ℝ) (q : ℝ)
    (nn : ∀ i ∈ s, 0 ≤ p i) (unit : ∑ i ∈ s, p i = 1)
    (hq : 4 ≤ q) (count : ∀ i ∈ s, 1+(q-2)*hit i ≤ N i)
    (freq : 1 ≤ q*(∑ i ∈ s, p i*hit i)) :
    3 ≤ 2*(∑ i ∈ s, p i*N i) := by
  have h : ∑ i ∈ s, (p i + (q-2)*(p i*hit i)) ≤ ∑ i ∈ s, p i*N i := by
    refine sum_le_sum fun i hi => ?_
    linarith only [mul_le_mul_of_nonneg_left (count i hi) (nn i hi)]
  rw [sum_add_distrib, ← mul_sum, unit] at h
  have pos : 0 < ∑ i ∈ s, p i*hit i := by
    by_contra! hn
    linarith [mul_nonpos_of_nonneg_of_nonpos (show 0 ≤ q by linarith) hn]
  linarith only [h, freq, mul_le_mul_of_nonneg_right hq pos.le]

/-- Affine forms whose square is identically one cannot have
two distinct nonzero linear coefficients. -/
theorem affine_pair (a b : ℝ) (h : 2*a*b = 0) : a = 0 ∨ b = 0 := by
  rcases mul_eq_zero.mp h with t|t
  · left
    linarith
  · exact Or.inr t

/-- A pivot set with pairwise disjoint closed neighborhoods can
have all its derivative signs aligned simultaneously. -/
theorem affine_range (p c : ℝ) (high : c+p ≤ 1) (low : -1 ≤ c-p) :
    p ≤ 1 := by linarith

/-- A direct control with m disjoint copies and one-copy variance v. -/
theorem copies (m v V M : ℝ) (hm : 0 < m) (hv : 0 < v)
    (variance : m*V = v) (influence : 2*m*M = V) :
    2*v*M = V^2 ∧ 0 < V := by
  constructor
  · rw [← variance]
    linarith only [congrArg (fun x : ℝ => x*V) influence]
  · by_contra! hn
    linarith [mul_nonpos_of_nonneg_of_nonpos hm.le hn]

/-- Projection against the original response via a test vector.
Point masses are absorbed into the pairing. -/
theorem projection (s : Finset I) (p g h : I → ℝ)
    (orth : ∑ i ∈ s, p i * (g i - h i) * h i = 0) :
    ∑ i ∈ s, p i * g i * h i = ∑ i ∈ s, p i * h i ^ 2 := by
  apply sub_eq_zero.mp
  rw [← sum_sub_distrib]
  exact (sum_congr rfl fun i _ => show p i*g i*h i - p i*h i^2 =
    p i*(g i-h i)*h i from by ring).trans orth

/-- Sum row projection peaks through the congestion bound, without
a discarded part. At the vertices L is retained total influence. -/
theorem exact_cost (s : Finset I) (L P : I → ℝ) (m r K : ℝ)
    (hm : 0 ≤ m) (hr : 0 ≤ r)
    (row : ∀ i ∈ s, L i ≤ m*(r*P i))
    (cost : ∑ i ∈ s, P i ≤ K) :
    ∑ i ∈ s, L i ≤ K*m*r := by
  refine (sum_le_sum row).trans ?_
  rw [← mul_sum, ← mul_sum]
  linarith only [mul_le_mul_of_nonneg_left cost (mul_nonneg hr hm)]

/-- Two weighted Cauchy estimates imply a capture bound without a
specified rare event. k is the peak budget constant per d squared. -/
theorem automatic (β V d C k M R S : ℝ) (hv : 0 < V) (hd : 0 ≤ d)
    (first : (β*V)^2 ≤ 2*d*S)
    (second : S ≤ M*(C*k*d^2)) (ratio : R*V^2 = d^2*M) :
    β^2 ≤ 2*k*d*C*R := by
  apply le_of_mul_le_mul_right _ (pow_pos hv 2)
  have b := mul_le_mul_of_nonneg_left second (show 0 ≤ 2*d by linarith)
  linarith only [first, b, congrArg (fun x : ℝ => 2*k*d*C*x) ratio]

/-- A weight vector supported on a set s must use at least one
point per nonzero projected pattern. -/
theorem patterns [DecidableEq J] (s : Finset I) (patterns : Finset J)
    (project : I → J) (mass : I → ℝ)
    (hit : ∀ j ∈ patterns,
      (∑ i ∈ s, if project i = j then mass i else 0) ≠ 0) :
    patterns.card ≤ s.card := by
  have sub : patterns ⊆ s.image project := by
    intro j hj
    by_contra hn
    apply hit j hj
    refine sum_eq_zero fun i hi => ?_
    have h : project i ≠ j := fun e => hn (mem_image.mpr ⟨i, hi, e⟩)
    exact if_neg h
  exact (card_le_card sub).trans card_image_le

/-- The union of the support on a fiber and one proposed point
has room for every pattern only when the fiber is large. -/
theorem extra_point [DecidableEq I] (s : Finset I) (x : I) (q : ℕ)
    (patterns_hit : q ≤ (insert x s).card) : q ≤ s.card+1 :=
  patterns_hit.trans (card_insert_le x s)

end Intermittency

#print axioms Intermittency.inner
#print axioms Intermittency.rare
#print axioms Intermittency.congestion
#print axioms Intermittency.capture
#print axioms Intermittency.half
#print axioms Intermittency.scale
#print axioms Intermittency.bad_fibers
#print axioms Intermittency.moment_gap
#print axioms Intermittency.affine_pair
#print axioms Intermittency.affine_range
#print axioms Intermittency.copies
#print axioms Intermittency.projection
#print axioms Intermittency.exact_cost
#print axioms Intermittency.automatic
#print axioms Intermittency.patterns
#print axioms Intermittency.extra_point
