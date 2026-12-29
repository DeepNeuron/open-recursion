import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Leakage
open Finset
variable {I J : Type}

/-- An incident label sampled from each nonempty mask transports
its mass to a coordinate. The split may be arbitrary. -/
theorem transport (masks : Finset I) (labels : Finset J)
    (w : I → ℝ) (a : I → J → ℝ)
    (unit : ∀ i ∈ masks, ∑ j ∈ labels, a i j = w i) :
    ∑ j ∈ labels, ∑ i ∈ masks, a i j = ∑ i ∈ masks, w i := by
  rw [sum_comm]
  exact sum_congr rfl unit

/-- A mask contained in a list sends all its incident mass to it.
The complement can only increase the received mass. -/
theorem projected (masks kept : Finset I) (labels block : Finset J)
    (a : I → J → ℝ) (w : I → ℝ) (q : ℝ)
    (ks : kept ⊆ masks) (bs : block ⊆ labels)
    (nn : ∀ i ∈ masks, ∀ j ∈ labels, 0 ≤ a i j)
    (unit : ∀ i ∈ masks, ∑ j ∈ labels, a i j = w i)
    (inside : ∀ i ∈ kept, ∀ j ∈ labels, j ∉ block → a i j = 0)
    (equal : ∀ j ∈ labels, ∑ i ∈ masks, a i j = q) :
    (labels.card : ℝ)*(∑ i ∈ kept, w i) ≤
    (block.card : ℝ)*(∑ i ∈ masks, w i) := by
  have total : ∑ i ∈ masks, w i = (labels.card : ℝ)*q := by
    rw [← transport masks labels w a unit, sum_congr rfl equal, sum_const, nsmul_eq_mul]
  have h : ∑ i ∈ kept, w i ≤ (block.card : ℝ)*q := by
    calc
      _ = ∑ i ∈ kept, ∑ j ∈ block, a i j := by
        refine sum_congr rfl fun i hi => ?_
        rw [← unit i (ks hi)]
        exact (sum_subset bs (fun j hj hn => inside i hi j hj hn)).symm
      _ ≤ ∑ i ∈ masks, ∑ j ∈ block, a i j :=
        sum_le_sum_of_subset_of_nonneg ks fun i hi _ => sum_nonneg fun j hj => nn i hi j (bs hj)
      _ = _ := by
        rw [sum_comm, sum_congr rfl (fun j hj => equal j (bs hj)), sum_const, nsmul_eq_mul]
  rw [total]
  exact (mul_le_mul_of_nonneg_left h (Nat.cast_nonneg labels.card)).trans_eq
    (show (labels.card : ℝ)*(block.card*q) = block.card*(labels.card*q) by ring)

/-- Averaged block sizes give the same obstruction for projected
energy of a symmetric family of rows. -/
theorem local_system (s : Finset I) (V N C : ℝ) (B L : I → ℝ)
    (h : ∀ i ∈ s, N*B i ≤ (L i-1)*V)
    (load : ∑ i ∈ s, L i ≤ (s.card : ℝ)*C) (hv : 0 ≤ V) :
    N*(∑ i ∈ s, B i) ≤ (s.card : ℝ)*(C-1)*V := by
  rw [mul_sum]
  refine (sum_le_sum h).trans ?_
  rw [← sum_mul, sum_sub_distrib, sum_const, nsmul_eq_mul]
  exact mul_le_mul_of_nonneg_right (by linarith) hv

/-- Every successor has conditional mass q under the exchangeable law. -/
theorem next_label (live target : Finset I) (w : I → ℝ) (q : ℝ)
    (sub : target ⊆ live)
    (unit : ∑ i ∈ live, w i = 1) (equal : ∀ i ∈ live, w i = q) :
    (live.card : ℝ)*(∑ i ∈ target, w i) = target.card := by
  rw [sum_congr rfl equal, sum_const, nsmul_eq_mul] at unit
  rw [sum_congr rfl (fun i hi => equal i (sub hi)), sum_const, nsmul_eq_mul]
  linarith only [congrArg (fun z : ℝ => target.card*z) unit]

/-- An odd part is the signed half difference. -/
theorem odd_part (a b : ℝ) :
    ((a-b)/2)^2 ≤ (a^2+b^2)/2 := by
  linarith only [sq_nonneg (a+b)]

theorem truncate (v rem : ℝ) :
    (v-rem)^2 ≤ 2*v^2+2*rem^2 := by
  linarith only [sq_nonneg (v+rem)]

/-- Sum the pointwise truncation estimate over the central event. -/
theorem central (s : Finset I) (v e : I → ℝ) (τ W : ℝ)
    (tilt : ∑ i ∈ s, (v i)^2 ≤ τ*W)
    (tail : ∑ i ∈ s, (e i)^2 ≤ τ*W) :
    ∑ i ∈ s, (v i-e i)^2 ≤ 4*τ*W := by
  refine (sum_le_sum fun i _ => truncate (v i) (e i)).trans ?_
  rw [sum_add_distrib, ← mul_sum, ← mul_sum]
  linarith

theorem retention (W odd tail τ : ℝ) (hw : 0 ≤ W)
    (ht : τ ≤ 1/8) (ho : W*(1-τ)/2 ≤ odd) (loss : tail ≤ τ*W) :
    W/4 ≤ odd-tail := by
  linarith only [hw, ho, loss, mul_le_mul_of_nonneg_right ht hw]

theorem late_leakage (W norm leak τ : ℝ) (ht : 0 ≤ τ)
    (retained : W/4 ≤ norm) (bad : leak ≤ 4*τ*W) :
    leak ≤ 16*τ*norm := by
  linarith only [bad, mul_le_mul_of_nonneg_left retained ht]

theorem integrated (V early late τ : ℝ)
    (lo : early ≤ 4*τ*V) (hi : late ≤ 16*τ*V) :
    early+late ≤ 20*τ*V := by linarith

theorem certificate (d : ℕ) (hd : 512 ≤ d) :
    20*(39/40 : ℝ)^d < 1/10000 := by
  have h := pow_le_pow_of_le_one (by norm_num : (0:ℝ) ≤ 39/40) (by norm_num) hd
  apply lt_of_le_of_lt (mul_le_mul_of_nonneg_left h (by norm_num : (0:ℝ) ≤ 20))
  norm_num

/-- Mean displacement of a tilted product exceeds the central cutoff.
x = t and y = 1 + t*a^2. -/
theorem displacement (x y : ℝ) (hx : 9/10 ≤ x) (hy : y ≤ 403/400)
    (nn : 0 ≤ y) : (8/5)^2*y^2 ≤ 3*x := by
  have h := pow_le_pow_left₀ nn hy 2
  linarith only [h, hx]

/-- The gain from using the true cell mean instead of a prediction.
The weights sum to one on the cell. -/
theorem cell (s : Finset I) (p g : I → ℝ) (m z : ℝ)
    (unit : ∑ i ∈ s, p i = 1) (mean : ∑ i ∈ s, p i*g i = m) :
    (∑ i ∈ s, p i*(g i-z)^2) = (∑ i ∈ s, p i*(g i-m)^2) + (z-m)^2 := by
  apply sub_eq_iff_eq_add'.mp
  rw [← sum_sub_distrib]
  calc
    _ = ∑ i ∈ s, (p i*g i*(2*(m-z))+p i*(z^2-m^2)) :=
      sum_congr rfl fun i _ => by ring
    _ = _ := by rw [sum_add_distrib, ← sum_mul, ← sum_mul, unit, mean]; ring

/-- Two responses that differ only in the tail can have equal
leakage despite different dependence on the outside coordinates. -/
theorem equal_leakage (core tail total : ℝ)
    (sum : total = core+tail) (ratio : 9999*tail = core) :
    10000*tail = total := by linarith

/-- A transcript-dependent prediction with the same leaf weights and
means as the fixed queries gets the same conditional-mean energy. -/
theorem matching (s : Finset I) (p m a : I → ℝ)
    (agree : ∀ i ∈ s, a i = m i) :
    (∑ i ∈ s, p i*a i^2) = ∑ i ∈ s, p i*m i^2 :=
  sum_congr rfl fun i hi => by rw [agree i hi]

end Leakage

#print axioms Leakage.transport
#print axioms Leakage.projected
#print axioms Leakage.local_system
#print axioms Leakage.next_label
#print axioms Leakage.odd_part
#print axioms Leakage.truncate
#print axioms Leakage.central
#print axioms Leakage.retention
#print axioms Leakage.late_leakage
#print axioms Leakage.integrated
#print axioms Leakage.certificate
#print axioms Leakage.displacement
#print axioms Leakage.cell
#print axioms Leakage.equal_leakage
#print axioms Leakage.matching
