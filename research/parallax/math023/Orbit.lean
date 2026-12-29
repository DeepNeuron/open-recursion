import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Orbit
open Finset
variable {I J : Type}

/-- On one orbit, the orthogonal residual has zero sum. -/
theorem decomposition (t : Finset J) (a : ℝ) (v : J → ℝ)
    (h : ∑ j ∈ t, v j = 0) :
    (∑ j ∈ t, (a+v j)^2) = (t.card : ℝ)*a^2 + ∑ j ∈ t, (v j)^2 := by
  have e : ∀ j, (a+v j)^2 = a^2+2*a*v j+(v j)^2 := fun _ => by ring
  simp only [e, sum_add_distrib, ← mul_sum, h, mul_zero, add_zero, sum_const, nsmul_eq_mul]

/-- Bound the energy of one selected entry of a zero-sum vector. -/
theorem entry (t : Finset J) (v : J → ℝ) (j : J) (hj : j ∈ t)
    (h : ∑ k ∈ t, v k = 0) :
    (t.card : ℝ)*(v j)^2 ≤ ((t.card:ℝ)-1)*∑ k ∈ t, (v k)^2 := by
  classical
  have h1 := sum_erase_add _ v hj
  have h2 : (∑ k ∈ t.erase j, (v k)^2) + (v j)^2 = ∑ k ∈ t, (v k)^2 :=
    sum_erase_add _ (fun k => (v k)^2) hj
  have hc : (∑ k ∈ t.erase j, v k)^2 ≤
      ((t.erase j).card : ℝ) * ∑ k ∈ t.erase j, (v k)^2 := by
    simpa using sum_mul_sq_le_sq_mul_sq (t.erase j) (fun _ => (1:ℝ)) v
  have card : ((t.erase j).card : ℝ)+1 = (t.card:ℝ) := by
    exact_mod_cast card_erase_add_one hj
  rw [show (∑ k ∈ t.erase j, v k) = -v j by linarith,
    show ((t.erase j).card : ℝ) = (t.card : ℝ)-1 by linarith, neg_sq] at hc
  rw [← h2]
  linarith only [hc]

theorem chosen (s : Finset I) (t : Finset J) (v : I → J → ℝ) (pick : I → J)
    (hp : ∀ i ∈ s, pick i ∈ t) (hv : ∀ i ∈ s, ∑ j ∈ t, v i j = 0) :
    (t.card:ℝ)*(∑ i ∈ s, (v i (pick i))^2) ≤
      ((t.card:ℝ)-1)*(∑ i ∈ s, ∑ j ∈ t, (v i j)^2) := by
  rw [mul_sum, mul_sum]
  exact sum_le_sum fun i hi => entry t (v i) (pick i) (hp i hi) (hv i hi)

/-- Weighted triangle estimate in coordinates. -/
theorem combine (s : Finset I) (x y : I → ℝ) (L a b : ℝ)
    (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hx : L*(∑ i ∈ s, (x i)^2) = a^2)
    (hy : L*(∑ i ∈ s, (y i)^2) ≤ b^2) :
    L*(∑ i ∈ s, (x i+y i)^2) ≤ (a+b)^2 := by
  have hs := sum_mul_sq_le_sq_mul_sq s x y
  have cross : L*(∑ i ∈ s, x i*y i) ≤ a*b := by
    have hsq : (L*(∑ i ∈ s, x i*y i))^2 ≤ (a*b)^2 := by
      calc
        _ ≤ (L*(∑ i ∈ s, (x i)^2))*(L*(∑ i ∈ s, (y i)^2)) := by
          linarith [mul_le_mul_of_nonneg_left hs (sq_nonneg L)]
        _ ≤ _ := by rw [hx, mul_pow]; exact mul_le_mul_of_nonneg_left hy (sq_nonneg _)
    by_contra! hbad
    nlinarith [mul_self_lt_mul_self (mul_nonneg ha hb) hbad]
  have e : ∀ i, (x i+y i)^2 = (x i)^2 + 2*(x i*y i) + (y i)^2 := fun _ => by ring
  simp only [e, sum_add_distrib, ← mul_sum]
  linarith

/-- Each nonempty data mask can be supported on at most one winning
set in the orbit. For an unsupported mask, choose any entry as an upper
bound. Rows are indexed by orbit and nonempty data mask. -/
theorem localization (s : Finset I) (t : Finset J) (mean : I → ℝ)
    (v : I → J → ℝ) (pick : I → J) (G E W a b : ℝ)
    (hp : ∀ i ∈ s, pick i ∈ t) (hv : ∀ i ∈ s, ∑ j ∈ t, v i j = 0)
    (hg : G ≤ ∑ i ∈ s, (mean i+v i (pick i))^2)
    (he : E = ∑ i ∈ s, ∑ j ∈ t, (mean i+v i j)^2)
    (hw : W = ∑ i ∈ s, ∑ j ∈ t, (v i j)^2)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (ha' : a^2 = E-W)
    (hb' : b^2 = ((t.card:ℝ)-1)*W) :
    (t.card:ℝ)*G ≤ (a+b)^2 := by
  have energy : E = (t.card:ℝ)*(∑ i ∈ s, (mean i)^2) + W := by
    rw [he, hw, mul_sum, ← sum_add_distrib]
    exact sum_congr rfl fun i hi => decomposition _ _ _ (hv i hi)
  apply (mul_le_mul_of_nonneg_left hg (Nat.cast_nonneg _)).trans
  apply combine s mean (fun i => v i (pick i)) _ a b ha hb
  · linarith
  · rw [hb', hw]
    exact chosen s t v pick hp hv

theorem loose (G E W a b L : ℝ) (hw : 0 ≤ W)
    (h : L*G ≤ (a+b)^2) (ha : a^2 = E-W) (hb : b^2 = (L-1)*W) :
    L*G ≤ 2*E+2*L*W := by
  linarith [sq_nonneg (a-b)]

theorem extremizer (L b : ℝ) :
    (1+(L-1)*b)^2 + (L-1)*(1-b)^2 = L*(1+(L-1)*b^2) := by ring

theorem sharp_pair (L b : ℝ) :
    (1+(L-1)*b) + (L-1)*(1-b) = L := by ring

end Orbit

#print axioms Orbit.decomposition
#print axioms Orbit.entry
#print axioms Orbit.chosen
#print axioms Orbit.combine
#print axioms Orbit.localization
#print axioms Orbit.loose
#print axioms Orbit.extremizer
#print axioms Orbit.sharp_pair
