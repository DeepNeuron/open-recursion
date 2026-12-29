import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Orbit
open Finset
variable {I J : Type}

/-- At each vertex exactly one of the two comparisons acts as a double flip. -/
theorem parallel (s : Finset I) (f p m r : I → ℝ)
    (action : ∀ x ∈ s, (p x = f x ∧ m x = r x) ∨ (p x = r x ∧ m x = f x)) :
    (∑ x ∈ s, (f x - p x)^2) + (∑ x ∈ s, (f x - m x)^2) =
      ∑ x ∈ s, (f x - r x)^2 := by
  rw [← sum_add_distrib]
  refine sum_congr rfl fun x hx => ?_
  rcases action x hx with ⟨a,b⟩|⟨a,b⟩ <;> rw [a,b] <;> ring

/-- Loss under averaging with an involution, point by point. -/
theorem fold (a b : ℝ) : 4*(a-(a+b)/2)^2 = (a-b)^2 := by ring

theorem pathPoint (a b c d : ℝ) :
    (a-d)^2 ≤ 3*((a-b)^2+(b-c)^2+(c-d)^2) := by
  linarith only [sq_nonneg ((a-b)-(b-c)), sq_nonneg ((b-c)-(c-d)),
    sq_nonneg ((a-b)-(c-d))]

/-- A three-step conjugate has two copies of the first edge and one
of the second. An edge norm is measured over all starting vertices. -/
theorem path (s : Finset I) (a b c d : I → ℝ) (U V : ℝ)
    (ab : ∑ x ∈ s, (a x-b x)^2 = U)
    (bc : ∑ x ∈ s, (b x-c x)^2 = V)
    (cd : ∑ x ∈ s, (c x-d x)^2 = U) :
    ∑ x ∈ s, (a x-d x)^2 ≤ 3*(2*U+V) := by
  calc
    _ ≤ ∑ x ∈ s, 3*((a x-b x)^2+(b x-c x)^2+(c x-d x)^2) :=
      sum_le_sum fun _ _ => pathPoint _ _ _ _
    _ = _ := by rw [← mul_sum, sum_add_distrib, sum_add_distrib, ab,bc,cd]; ring

/-- The two endpoint maps are opposite signed swaps. -/
theorem negative (loss direct alternate U V : ℝ)
    (partition : direct+alternate = 4*loss)
    (route : alternate ≤ 3*(2*U+V))
    (nn : 0 ≤ direct) (nu : 0 ≤ U) (nv : 0 ≤ V) :
    4*loss ≤ direct+3*(2*U+V) ∧ direct+3*(2*U+V) ≤ 4*(direct+2*U+V) := by
  constructor <;> linarith

/-- Total squared mass discarded by a set of folds is at most the sum
of their individual costs. Multiplicity equals the number of failed tests. -/
theorem discard (s : Finset I) (t : Finset J) (w : I → ℝ) (hit : J → I → ℝ)
    (nn : ∀ i ∈ s, 0 ≤ w i)
    (covered : ∀ i ∈ s, 1 ≤ ∑ j ∈ t, hit j i) :
    ∑ i ∈ s, w i ≤ ∑ j ∈ t, ∑ i ∈ s, hit j i*w i := by
  rw [sum_comm]
  refine sum_le_sum fun i hi => ?_
  rw [← sum_mul]
  exact le_mul_of_one_le_left (nn i hi) (covered i hi)

/-- A private bit reads the coefficient of its generator in a product.
With the remaining coordinates held fixed this also gives a right inverse. -/
theorem pivot (s : Finset I) (k : I) (u b : I → ℝ) (hk : k ∈ s)
    (own : b k = 1) (other : ∀ i ∈ s, i ≠ k → b i = 0) :
    ∑ i ∈ s, u i*b i = u k := by
  rw [sum_eq_single k]
  · rw [own, mul_one]
  · intro i hi ne
    rw [other i hi ne, mul_zero]
  · exact fun h => (h hk).elim

/-- After matching a latent row to its pivot, the physical row includes
all its coefficients and perhaps additional nonnegative terms. -/
theorem privateRow (s t : Finset I) (a : I → ℝ) (sub : s ⊆ t) :
    ∑ i ∈ s, (a i)^2 ≤ ∑ i ∈ t, (a i)^2 :=
  sum_le_sum_of_subset_of_nonneg sub (fun _ _ _ => sq_nonneg _)

/-- Error budget in units of variance, with a certified influence bound
on the final projection and contraction through the private bit. -/
theorem transfer (V W E D M m k : ℝ) (live : 0 ≤ V-E-D)
    (budget : V ≤ W+E+D) (latent : W^2 ≤ 4*k^2*m) (le : m ≤ M) :
    (V-E-D)^2 ≤ 4*k^2*M := by
  have h : V-E-D ≤ W := by linarith
  exact ((pow_le_pow_left₀ live h 2).trans latent).trans
    (mul_le_mul_of_nonneg_left le (by positivity))

/-- Cauchy on the occupied part of an orbit, followed by the counting bound.
q is the mass after averaging. -/
theorem sparse (s : Finset I) (a : I → ℝ) (q n b : ℝ) (hn : 0 < n)
    (eq : q*n = (∑ i ∈ s, a i)^2) (occ : (s.card : ℝ) ≤ b*n) :
    q ≤ b * ∑ i ∈ s, (a i)^2 := by
  have cs : (∑ i ∈ s, a i)^2 ≤ (s.card : ℝ)*(∑ i ∈ s, (a i)^2) := by
    simpa using sum_mul_sq_le_sq_mul_sq s (fun _ => (1:ℝ)) a
  apply le_of_mul_le_mul_right _ hn
  linarith only [eq, cs, mul_le_mul_of_nonneg_right occ
    (sum_nonneg (s := s) (f := fun i => (a i)^2) fun i _ => sq_nonneg _)]

/-- Sum a pointwise affine leakage bound in the random edge count. -/
theorem leak (s : Finset I) (w j y : I → ℝ) (a b V T : ℝ)
    (nn : ∀ i ∈ s, 0 ≤ w i)
    (total : ∑ i ∈ s, w i = V) (degree : ∑ i ∈ s, j i*w i = T)
    (cap : ∀ i ∈ s, y i ≤ a+b*j i) :
    ∑ i ∈ s, y i*w i ≤ a*V+b*T := by
  calc
    _ ≤ ∑ i ∈ s, (a+b*j i)*w i :=
      sum_le_sum fun i hi => mul_le_mul_of_nonneg_right (cap i hi) (nn i hi)
    _ = _ := by simp_rw [add_mul, mul_assoc]; rw [sum_add_distrib, ← mul_sum, ← mul_sum, total, degree]

/-- For m=17*k² the normalized linear argument has second moment 1/68.
The wave estimate gives a strictly positive uniform variance. -/
theorem signal (v c : ℝ) (vbound : 1/68 - 1/68^2 ≤ v)
    (cbound : 1/68 - 1/(2*68^2) ≤ c) :
    1/70 ≤ v ∧ 0 < c := by
  constructor <;> linarith


/-- Numeric constants for the disjoint-product obstruction. V is the
variance and T is total influence on independent edge variables. -/
theorem vanishing (k V T W : ℝ) (hk : 1 ≤ k) (hv : 1/70 ≤ V) (ht : T ≤ 1/51)
    (charge : k*W ≤ 2*V + 5/8*T) : W ≤ 3*V/k := by
  apply (le_div_iff₀ (by linarith : 0 < k)).mpr
  linarith

theorem rates (k : ℝ) (hk : 1 ≤ k) :
    2*k/(17*k^2-1) ≤ 1/(8*k) ∧
    2*(k+1)/(17*k^2-2*k+1) ≤ 1/(4*k) := by
  have h := mul_le_mul_of_nonneg_left hk (by linarith : 0 ≤ k)
  constructor
  · apply (div_le_div_iff₀ (by linarith : 0 < 17*k^2-1) (by linarith : 0 < 8*k)).mpr
    linarith
  · apply (div_le_div_iff₀ (by linarith : 0 < 17*k^2-2*k+1) (by linarith : 0 < 4*k)).mpr
    linarith [sq_nonneg (k-1)]

/-- The two parts need not remain orthogonal after projection. -/
theorem crossTerm (s : Finset I) (a b : I → ℝ) :
    ∑ i ∈ s, (a i+b i)^2 ≤ 2*(∑ i ∈ s, (a i)^2) + 2*(∑ i ∈ s, (b i)^2) := by
  rw [mul_sum, mul_sum, ← sum_add_distrib]
  refine sum_le_sum fun i _ => ?_
  linarith only [sq_nonneg (a i-b i)]

theorem combine (V T W A B k : ℝ) (hk : 1 ≤ k) (hv : 1/70 ≤ V) (ht : T ≤ 1/51)
    (first : k*A ≤ V+T/16) (second : k*B ≤ T/4) (mix : W ≤ 2*A+2*B) :
    W ≤ 3*V/k := by
  apply vanishing k V T W hk hv ht
  linarith only [first,second,mul_le_mul_of_nonneg_left mix (by linarith : 0 ≤ k)]

end Orbit
#print axioms Orbit.parallel
#print axioms Orbit.fold
#print axioms Orbit.pathPoint
#print axioms Orbit.path
#print axioms Orbit.negative
#print axioms Orbit.discard
#print axioms Orbit.pivot
#print axioms Orbit.privateRow
#print axioms Orbit.transfer
#print axioms Orbit.sparse
#print axioms Orbit.leak
#print axioms Orbit.signal

#print axioms Orbit.vanishing
#print axioms Orbit.rates
#print axioms Orbit.crossTerm
#print axioms Orbit.combine
