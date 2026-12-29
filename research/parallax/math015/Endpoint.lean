import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Endpoint
open Finset

/-- One-coordinate fourth moment step for the 2 to 4 estimate.
Here a and b are the already smoothed constant and linear parts. -/
theorem fourth (a b r : ℝ) (hr : 3*r^2 = 1) :
    ((a+r*b)^4 + (a-r*b)^4)/2 ≤ a^4 + 2*a^2*b^2 + b^4 := by
  have h : r^4 = 1/9 := by
    have t : r^2 = 1/3 := by linarith
    rw [show 4 = 2*2 from rfl, pow_mul, t]
    norm_num
  linarith only [congrArg (fun x : ℝ => x*(a^2*b^2)) hr,
    congrArg (fun x : ℝ => x*b^4) h, sq_nonneg (b^2)]

/-- Squared Cauchy estimates used in the dual interpolation argument.
Y is the damped squared norm and B is the original squared norm. -/
theorem dual (Y L B U : ℝ) (hy : 0 ≤ Y) (hb : 0 ≤ B)
    (c1 : Y^2 ≤ L*U) (c2 : U^2 ≤ B*Y^2) :
    Y^2 ≤ L^2*B := by
  rcases hy.eq_or_lt with h | h
  · subst Y
    simpa using mul_nonneg (sq_nonneg L) hb
  apply le_of_mul_le_mul_right _ (pow_pos h 2)
  calc
    _ ≤ (L*U)^2 := by rw [← sq]; exact pow_le_pow_left₀ (sq_nonneg _) c1 2
    _ ≤ _ := by
      rw [mul_pow, mul_assoc]
      exact mul_le_mul_of_nonneg_left c2 (sq_nonneg _)

theorem row_cap (Y L B m : ℝ) (hl : 0 ≤ L) (hm : 0 ≤ m)
    (bound : Y^2 ≤ L^2*B) (cap : B ≤ m^2) : Y ≤ L*m := by
  have h := bound.trans (mul_le_mul_of_nonneg_left cap (sq_nonneg L))
  rw [← mul_pow] at h
  nlinarith [mul_nonneg hl hm]

theorem aggregate {ι : Type} (s : Finset ι) (Y L : ι → ℝ) (m d : ℝ)
    (hm : 0 ≤ m) (row : ∀ i ∈ s, Y i ≤ L i*m)
    (budget : ∑ i ∈ s, L i ≤ 2*d) :
    ∑ i ∈ s, Y i ≤ 2*d*m := by
  exact (sum_le_sum row).trans (by rw [← sum_mul]; exact mul_le_mul_of_nonneg_right budget hm)

theorem ratio (V G d m R : ℝ) (hv : 0 < V) (hg : 0 ≤ G)
    (bound : V*G ≤ 2*d*m) (scale : R*V^2 = d^2*m^2) :
    G^2 ≤ 4*R := by
  apply le_of_mul_le_mul_right _ (pow_pos hv 2)
  have h := pow_le_pow_left₀ (mul_nonneg hv.le hg) bound 2
  linarith only [h, scale]

/-- Exponents count the remaining labels after one deletion. -/
def profile (s : Finset ℕ) (w : ℕ → ℝ) (t : ℝ) := ∑ k ∈ s, w k*t^k

theorem endpoint (s : Finset ℕ) (w : ℕ → ℝ) (hw : ∑ k ∈ s, w k = 1) :
    profile s w 1 = 1 := by simp [profile, hw]

theorem split (k m : ℕ) (t : ℝ) (ht : 0 ≤ t) (hu : t ≤ 1) :
    t^k ≤ 3^m * (1/3 : ℝ)^k + t^m := by
  by_cases h : m ≤ k
  · exact (pow_le_pow_of_le_one ht hu h).trans
      (le_add_of_nonneg_left (mul_nonneg (pow_nonneg (by norm_num) _) (pow_nonneg (by norm_num) _)))
  have e := pow_le_pow_of_le_one (by norm_num : (0:ℝ) ≤ 1/3) (by norm_num)
    (le_of_not_ge h)
  have a := mul_le_mul_of_nonneg_left e (pow_nonneg (by norm_num) m : (0:ℝ) ≤ 3^m)
  rw [← mul_pow] at a
  norm_num at a
  exact (pow_le_one₀ ht hu).trans (a.trans (le_add_of_nonneg_right (pow_nonneg ht m)))

theorem envelope (s : Finset ℕ) (w : ℕ → ℝ)
    (nn : ∀ k ∈ s, 0 ≤ w k) (hw : ∑ k ∈ s, w k = 1)
    (m : ℕ) (t : ℝ) (ht : 0 ≤ t) (hu : t ≤ 1) :
    profile s w t ≤ 3^m * profile s w (1/3) + t^m := by
  calc
    _ ≤ ∑ k ∈ s, w k * (3^m * (1/3 : ℝ)^k + t^m) :=
      sum_le_sum fun k hk => mul_le_mul_of_nonneg_left (split k m t ht hu) (nn k hk)
    _ = _ := by
      simp only [mul_add, sum_add_distrib, ← sum_mul, hw, one_mul, profile, mul_sum]
      exact congrArg (fun z => z + t^m) (sum_congr rfl fun k _ => by ring)

/-- A dimension-free epsilon estimate, with explicit geometric cutoff. -/
theorem escape (s : Finset ℕ) (w : ℕ → ℝ)
    (nn : ∀ k ∈ s, 0 ≤ w k) (hw : ∑ k ∈ s, w k = 1)
    (m : ℕ) (t ε R : ℝ) (ht : 0 ≤ t) (hu : t ≤ 1) (he : 0 < ε)
    (tail : t^m ≤ ε/2) (small : 16*(3^m)^2*R < ε^2)
    (anchor : (profile s w (1/3))^2 ≤ 4*R) :
    profile s w t < ε := by
  have a := mul_le_mul_of_nonneg_left anchor (sq_nonneg ((3:ℝ)^m))
  have b : (3^m * profile s w (1/3))^2 < (ε/2)^2 := by
    rw [mul_pow]
    linarith only [a, small]
  have c : 3^m * profile s w (1/3) < ε/2 := by nlinarith
  linarith only [c, tail, envelope s w nn hw m t ht hu]

/-- Transfer the anchor after greedily removing heavy coordinates.
The mass loss is at most e*V and the retained peak is capped by
K*M ≤ e*V, where K*V ≥ d². -/
theorem transfer (e V d K m a y : ℝ)
    (hv : 0 < V) (ha : 0 ≤ a)
    (budget : d^2 ≤ K*V) (peak : K*m^2 ≤ e*V)
    (scale : a^2 = e) (retained : y ≤ 2*d*m) :
    e*V + y ≤ (e+2*a)*V := by
  have h := mul_le_mul_of_nonneg_right budget (sq_nonneg m)
  have j := mul_le_mul_of_nonneg_right peak hv.le
  have l : (d*m)^2 ≤ (a*V)^2 := by
    linarith only [h, j, congrArg (fun x : ℝ => x*V^2) scale]
  have q : d*m ≤ a*V := by nlinarith [mul_nonneg ha hv.le]
  linarith

end Endpoint

#print axioms Endpoint.fourth
#print axioms Endpoint.dual
#print axioms Endpoint.row_cap
#print axioms Endpoint.aggregate
#print axioms Endpoint.ratio
#print axioms Endpoint.endpoint
#print axioms Endpoint.split
#print axioms Endpoint.envelope
#print axioms Endpoint.escape
#print axioms Endpoint.transfer
