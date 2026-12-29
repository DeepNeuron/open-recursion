import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace OrderProbe
open Finset
variable {I J : Type}

/-- Two independent draws with a common law. For spin-glass overlap,
take v to be the vector of all ordered spin products. For Fourier mask
overlap, take v to be the vector of membership flags. -/
theorem replicas (s : Finset I) (t : Finset J) (p : I → ℝ) (v : I → J → ℝ) :
    (∑ i ∈ s, ∑ k ∈ s, p i * p k * (∑ j ∈ t, v i j * v k j)) =
    ∑ j ∈ t, (∑ i ∈ s, p i * v i j)^2 := by
  simp only [mul_sum]
  conv_lhs =>
    arg 2
    ext i
    rw [sum_comm]
  rw [sum_comm]
  refine sum_congr rfl fun j _ => ?_
  rw [sq, sum_mul]
  refine sum_congr rfl fun i _ => ?_
  rw [mul_sum]
  exact sum_congr rfl fun k _ => by ring

/-- An upper bound on the overlap using a maximum marginal and a
budget for the sum of marginals. Use unnormalized influences. -/
theorem overlap_cap (t : Finset J) (a : J → ℝ) (M d V : ℝ)
    (nn : ∀ j ∈ t, 0 ≤ a j) (cap : ∀ j ∈ t, a j ≤ M)
    (hm : 0 ≤ M) (total : ∑ j ∈ t, a j ≤ d*V) :
    ∑ j ∈ t, (a j)^2 ≤ M*d*V := by
  calc
    _ ≤ ∑ j ∈ t, M*a j := sum_le_sum fun j hj => by
      rw [sq]
      exact mul_le_mul_of_nonneg_right (cap j hj) (nn j hj)
    _ ≤ _ := by rw [← mul_sum, mul_assoc]; exact mul_le_mul_of_nonneg_left total hm

/-- A pair expectation is one minus twice the separation probability. -/
theorem flip (s : Finset I) (p b : I → ℝ) (one : ∑ i ∈ s, p i = 1) :
    (∑ i ∈ s, p i * (1 - 2*b i)) = 1 - 2*(∑ i ∈ s, p i*b i) := by
  simp only [mul_sub, mul_one, sum_sub_distrib, one]
  rw [mul_sum]
  exact congrArg (fun x : ℝ => 1-x) (sum_congr rfl fun i _ => by ring)

/-- A single measurement with no broken pair is kept. Counting broken
pairs separately gives a one-sided bound, even for dependent breaks. -/
theorem survival (s : Finset I) (t : Finset J) (p keep : I → ℝ)
    (bad : I → J → ℝ) (nn : ∀ i ∈ s, 0 ≤ p i)
    (cover : ∀ i ∈ s, 1 - keep i ≤ ∑ j ∈ t, bad i j) :
    (∑ i ∈ s, p i) - (∑ j ∈ t, ∑ i ∈ s, p i * bad i j) ≤
      ∑ i ∈ s, p i * keep i := by
  rw [sub_le_iff_le_add, sum_comm, ← sum_add_distrib]
  refine sum_le_sum fun i hi => ?_
  rw [← mul_sum, ← mul_add]
  exact le_mul_of_one_le_right (nn i hi) (by linarith [cover i hi])

/-- Projection only discards weights, and each projected label has
a physical representative with the same retained incidences. -/
theorem representative (s : Finset I) (w a b : I → ℝ) (M : ℝ)
    (nn : ∀ i ∈ s, 0 ≤ w i) (sub : ∀ i ∈ s, b i ≤ a i)
    (cap : ∑ i ∈ s, w i*a i ≤ M) :
    ∑ i ∈ s, w i*b i ≤ M :=
  (sum_le_sum fun i hi => mul_le_mul_of_nonneg_left (sub i hi) (nn i hi)).trans cap

/-- A retained mode pays at least r physical positions per block. -/
theorem size_drop (s : Finset I) (width : I → ℕ) (r d : ℕ)
    (wide : ∀ i ∈ s, r ≤ width i) (budget : ∑ i ∈ s, width i ≤ d) :
    r*s.card ≤ d := by
  have h := (sum_le_sum wide).trans budget
  simpa [sum_const, Nat.mul_comm] using h

/-- Cross multiplication of R' < R for the projected and original
parameters. No division at zero. -/
theorem descent (D d m M W V r : ℝ)
    (hd : 0 ≤ D) (hdp : 0 < d) (cap : m ≤ M) (pos : 0 < M)
    (hv : 0 < V) (hr : 0 < r) (cost : r*D ≤ d) (gain : V < r*W) :
    D^2*m*V^2 < d^2*M*W^2 := by
  have h : D*V < d*W := by
    apply lt_of_mul_lt_mul_left _ hr.le
    linarith only [mul_lt_mul_of_pos_left gain hdp, mul_le_mul_of_nonneg_right cost hv.le]
  have hs := mul_self_lt_mul_self (mul_nonneg hd hv.le) h
  calc
    _ = m*(D*V*(D*V)) := by ring
    _ ≤ M*(D*V*(D*V)) := mul_le_mul_of_nonneg_right cap (mul_self_nonneg _)
    _ < M*(d*W*(d*W)) := mul_lt_mul_of_pos_left hs pos
    _ = _ := by ring


/-- Restoring the pivot to a derivative outcome recovers the original
mask weight, since the |S| incident rows each contribute w/|S|. -/
theorem restore (s : Finset I) (w : ℝ) (hs : (s.card : ℝ) ≠ 0) :
    (∑ _i ∈ s, w / (s.card : ℝ)) = w := by
  rw [sum_const, nsmul_eq_mul, mul_div_cancel₀ _ hs]

/-- A bit of information unobserved by two moments. For a projective
plane of order q, the two defect counts have the same two moments. -/
theorem design_moments (q : ℝ) :
    let L := q^2+q+1
    q^3+L = q*L+1 ∧
    L*(q+1) = q*L+L ∧
    L*(q+1)^2 = q*L+L^2 := by
  dsimp
  exact ⟨by ring, by ring, by ring⟩

/-- The gap after t complete copies, shared padding all defective. -/
theorem fano_fraction : (17*8 : ℝ)/256 = 17/32 ∧ (1:ℝ)/2 < 17/32 := by
  norm_num

def left : List Nat := [0,0,0,0,0,0,0,0,11,22,44,88,49,98,69]
def right : List Nat := [1,2,4,8,16,32,64,1,2,4,8,16,32,64,127]

def both (l : List Nat) (i j : Fin 7) : Nat :=
  (l.filter fun m => m.testBit i.val && m.testBit j.val).length

set_option maxRecDepth 4096 in
set_option maxHeartbeats 2000000 in
theorem fano_incidence : ∀ i j : Fin 7, both left i j = both right i j := by
  decide

theorem fano_empty : left.count 0 = 8 ∧ right.count 0 = 0 := by
  decide

/-- Distance above two excludes all off-diagonal reduced entries from
distinct payloads. -/
theorem distance (s : Finset I) (u v : I → ℝ) (a : Finset I)
    (small : a.card ≤ 2)
    (far : 2 < (s.filter fun i => u i ≠ v i).card) :
    ¬ (∀ i ∈ s, i ∉ a → u i = v i) := by
  intro equal
  have h : (s.filter fun i => u i ≠ v i) ⊆ a := by
    intro i hi
    obtain ⟨his, ne⟩ := mem_filter.mp hi
    by_contra hn
    exact ne (equal i his hn)
  exact (not_lt_of_ge ((card_le_card h).trans small)) far

/-- Joint law of two binary measurements from their first moments
and joint inclusion probability, expressed as unnormalized counts. -/
theorem binary_table (n a b c : ℝ) (x y z w : ℝ)
    (total : x+y+z+w=n) (ha : y+w=a) (hb : z+w=b) (hc : w=c) :
    x=n-a-b+c ∧ y=a-c ∧ z=b-c ∧ w=c := by
  exact ⟨by linarith, by linarith, by linarith, hc⟩
/-- The generating function estimates the mass of zero defects. -/
theorem finite_probe (s : Finset I) (p : I → ℝ) (k : I → ℕ) (z : ℝ)
    (nn : ∀ i ∈ s, 0 ≤ p i) (unit : ∑ i ∈ s, p i = 1)
    (hz : 0 ≤ z) (hz' : z ≤ 1) :
    0 ≤ (∑ i ∈ s, p i*z^(k i)) - (∑ i ∈ s, p i*(if k i = 0 then 1 else 0)) ∧
    (∑ i ∈ s, p i*z^(k i)) - (∑ i ∈ s, p i*(if k i = 0 then 1 else 0)) ≤ z := by
  rw [← sum_sub_distrib]
  constructor
  · refine sum_nonneg fun i hi => ?_
    rw [← mul_sub]
    apply mul_nonneg (nn i hi)
    cases h : k i with
    | zero => simp
    | succ n => simpa using pow_nonneg hz (n+1)
  · calc
      _ ≤ ∑ i ∈ s, p i*z := by
        refine sum_le_sum fun i hi => ?_
        rw [← mul_sub]
        apply mul_le_mul_of_nonneg_left _ (nn i hi)
        cases h : k i with
        | zero => simpa using hz
        | succ n =>
          have l := pow_le_pow_of_le_one hz hz' (show 1 ≤ n+1 from Nat.succ_pos n)
          simpa using l
      _ = z := by rw [← sum_mul, unit, one_mul]

end OrderProbe

#print axioms OrderProbe.replicas
#print axioms OrderProbe.overlap_cap
#print axioms OrderProbe.flip
#print axioms OrderProbe.survival
#print axioms OrderProbe.representative
#print axioms OrderProbe.size_drop
#print axioms OrderProbe.descent
#print axioms OrderProbe.restore
#print axioms OrderProbe.design_moments
#print axioms OrderProbe.fano_fraction
#print axioms OrderProbe.fano_incidence
#print axioms OrderProbe.fano_empty
#print axioms OrderProbe.distance
#print axioms OrderProbe.binary_table
#print axioms OrderProbe.finite_probe
