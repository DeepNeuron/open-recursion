import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Extraction
open Finset
variable {I J : Type}

/-- Only one witness is charged per successful trial. -/
theorem charge [DecidableEq J] (s : Finset I) (u : Finset J)
    (target : I → J) (mass : I → ℝ) (hit : ∀ i ∈ s, target i ∈ u) :
    (∑ j ∈ u, ∑ i ∈ s, if target i = j then mass i else 0) = ∑ i ∈ s, mass i := by
  rw [sum_comm]
  refine sum_congr rfl fun i hi => ?_
  simp [hit i hi]

/-- The probability of an outside start and a selected witness is at
least a quarter for each target in the candidate set. -/
theorem quarter (s : Finset I) (outcomes : Finset J)
    (w : I → ℝ) (prob : J → ℝ) (readout : J → I → ℝ)
    (nonneg : ∀ i ∈ s, 0 ≤ w i)
    (marginal : ∀ i ∈ s, 1 ≤ 4 * ∑ j ∈ outcomes, prob j * readout j i) :
    ∑ i ∈ s, w i ≤ 4 * ∑ j ∈ outcomes, prob j * ∑ i ∈ s, w i * readout j i := by
  calc
    _ ≤ ∑ i ∈ s, 4 * ∑ j ∈ outcomes, prob j * (w i * readout j i) := by
      refine sum_le_sum fun i hi => ?_
      have h := mul_le_mul_of_nonneg_left (marginal i hi) (nonneg i hi)
      rw [mul_one] at h
      apply h.trans_eq
      rw [← mul_assoc, mul_sum, mul_sum]
      exact sum_congr rfl fun j _ => by ring
    _ = _ := by rw [← mul_sum, sum_comm]; simp only [mul_sum]

theorem fixed (s : Finset I) (prob value : I → ℝ) (H : ℝ)
    (nn : ∀ i ∈ s, 0 ≤ prob i) (mass : ∑ i ∈ s, prob i = 1)
    (avg : H ≤ 4 * ∑ i ∈ s, prob i * value i) :
    ∃ i ∈ s, H ≤ 4 * value i := by
  have hn : s.Nonempty := by
    by_contra h
    rw [not_nonempty_iff_eq_empty.mp h, sum_empty] at mass
    norm_num at mass
  obtain ⟨k, hk, high⟩ := exists_max_image s value hn
  refine ⟨k, hk, avg.trans ?_⟩
  apply mul_le_mul_of_nonneg_left _ (by norm_num)
  calc
    _ ≤ ∑ i ∈ s, prob i * value k := sum_le_sum fun i hi =>
      mul_le_mul_of_nonneg_left (high i hi) (nn i hi)
    _ = _ := by rw [← sum_mul, mass, one_mul]

/-- One step of conditional expectation for deterministic extraction. -/
theorem choose (x y : ℝ) : (x+y)/2 ≤ max x y := by
  linarith [le_max_left x y, le_max_right x y]

theorem coordinate_budget (s : Finset I) (v : I → ℝ) (V M : ℝ)
    (cap : ∀ i ∈ s, v i * V ≤ M) :
    (∑ i ∈ s, v i)*V ≤ (s.card : ℝ)*M := by
  rw [sum_mul]
  calc
    _ ≤ ∑ _i ∈ s, M := sum_le_sum cap
    _ = _ := by simp

/-- purity = tr((F Fᵀ)^2) with unnormalized trace p.
The assumption r * purity = p^2 defines the participation ratio. -/
theorem effective (p purity H r : ℝ) (hp : 0 < p) (hr : 0 ≤ r)
    (bound : purity ≤ p*H) (ratio : r*purity = p^2) :
    p ≤ r*H := by
  apply le_of_mul_le_mul_left _ hp
  linarith only [ratio, mul_le_mul_of_nonneg_left bound hr]

theorem fixed_effective (p H r q : ℝ) (hr : 0 ≤ r)
    (compression : p ≤ r*H) (cut : H ≤ 4*q) : p ≤ 4*r*q := by
  linarith only [compression, mul_le_mul_of_nonneg_left cut hr]

/-- Clearance of denominators for the Song–Yue scale. -/
theorem song_scale (p r H K V M d R : ℝ)
    (hv : 0 < V) (hr : 0 ≤ r) (hm : 0 ≤ M)
    (compression : p ≤ r*H) (cap : H*V ≤ K*M)
    (budget : K*V ≤ 2*d^2) (ratio : R*V^2 = d^2*M) : p ≤ 2*r*R := by
  have h := mul_le_mul_of_nonneg_right compression hv.le
  have a : p*V ≤ r*(K*M) := by linarith only [h, mul_le_mul_of_nonneg_left cap hr]
  have b := mul_le_mul_of_nonneg_right a hv.le
  have c := mul_le_mul_of_nonneg_left budget (mul_nonneg hr hm)
  have e := congrArg (fun x : ℝ => 2*r*x) ratio
  apply le_of_mul_le_mul_right _ (pow_pos hv 2)
  ring_nf at b c e ⊢
  linarith only [b,c,e]

/-- A top-r observation bounds the success-scaled mass of those modes. -/
theorem modes (energy B r K V M : ℝ)
    (hv : 0 ≤ V) (top : energy ≤ B) (cap : B*V ≤ r*K*M) :
    energy*V ≤ r*K*M := (mul_le_mul_of_nonneg_right top hv).trans cap

/-- The counterexample's repeated row and residual diagonal. -/
theorem heavy (L u v : ℝ) :
    (L+2)*u^2 + L*v^2 = (L+1)*u^2 + (u^2 + L*v^2) := by ring

theorem crossing (n k : ℝ) : 4*(k*(n-k)) ≤ n^2 := by
  linarith only [sq_nonneg (n-2*k)]

theorem complete_spectrum (n : ℝ) :
    (n-1)^4 + (n-1) = n*(n-1)*(n^2-3*n+3) := by ring

/-- A first-label observer may erase just the initial label, because
a valid continuation never revisits it. -/
theorem erase_start [DecidableEq J] (T tail : Finset J) (i : J) (fresh : i ∉ tail) :
    i ∉ T.erase i ∧ (∃ j ∈ tail, j ∈ T.erase i) ↔ ∃ j ∈ tail, j ∈ T := by
  constructor
  · rintro ⟨_, j, hj, hit⟩
    exact ⟨j, hj, (mem_erase.mp hit).2⟩
  · rintro ⟨j, hj, hit⟩
    have ne : j ≠ i := by
      intro e
      exact fresh (e ▸ hj)
    exact ⟨by simp, j, hj, mem_erase.mpr ⟨ne, hit⟩⟩

/-- Any optimum hit missed by T is counted by some singleton gain. -/
theorem cover_step [DecidableEq J] (s : Finset I) (O : Finset J)
    (w : I → ℝ) (won now : I → ℝ) (gain : J → I → ℝ) (best : ℝ)
    (nn : ∀ i ∈ s, 0 ≤ w i)
    (pointwise : ∀ i ∈ s, won i - now i ≤ ∑ j ∈ O, gain j i)
    (maximum : ∀ j ∈ O, (∑ i ∈ s, w i * gain j i) ≤ best) :
    (∑ i ∈ s, w i * won i) - (∑ i ∈ s, w i * now i) ≤ (O.card : ℝ)*best := by
  rw [← sum_sub_distrib]
  calc
    _ ≤ ∑ i ∈ s, ∑ j ∈ O, w i * gain j i := by
      refine sum_le_sum fun i hi => ?_
      rw [← mul_sub, ← mul_sum]
      exact mul_le_mul_of_nonneg_left (pointwise i hi) (nn i hi)
    _ ≤ _ := by
      rw [sum_comm]
      exact (sum_le_sum maximum).trans_eq (by simp)

/-- Iterate the one-step greedy gap estimate. -/
theorem greedy_gap (gap : ℕ → ℝ) (q : ℝ) (hq : 0 ≤ q) (steps : ℕ)
    (decay : ∀ k < steps, gap (k+1) ≤ q * gap k) :
    gap steps ≤ q^steps * gap 0 := by
  induction steps with
  | zero => simp
  | succ n ih =>
    have prev := ih (fun k hk => decay k (Nat.lt_succ_of_lt hk))
    refine (decay n (Nat.lt_succ_self n)).trans ?_
    rw [pow_succ', mul_assoc]
    exact mul_le_mul_of_nonneg_left prev hq

end Extraction

#print axioms Extraction.charge
#print axioms Extraction.quarter
#print axioms Extraction.fixed
#print axioms Extraction.choose
#print axioms Extraction.coordinate_budget
#print axioms Extraction.effective
#print axioms Extraction.fixed_effective
#print axioms Extraction.song_scale
#print axioms Extraction.modes
#print axioms Extraction.heavy
#print axioms Extraction.crossing
#print axioms Extraction.complete_spectrum
#print axioms Extraction.erase_start
#print axioms Extraction.cover_step
#print axioms Extraction.greedy_gap
