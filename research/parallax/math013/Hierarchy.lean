import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Hierarchy
open Finset

variable {I J : Type}

/-- A gate applied on both ends of every resampling pair. -/
theorem paired (s : Finset I) (x y p : I → ℝ) (φ : ℝ → ℝ)
    (hp : ∀ i ∈ s, 0 ≤ p i)
    (lip : ∀ a b, (φ a - φ b)^2 ≤ (a-b)^2) :
    ∑ i ∈ s, p i * (φ (x i) - φ (y i))^2 ≤
      ∑ i ∈ s, p i * (x i - y i)^2 := by
  exact sum_le_sum fun i hi => mul_le_mul_of_nonneg_left (lip _ _) (hp i hi)

theorem centered (s : Finset I) (p x : I → ℝ) (m : ℝ)
    (total : ∑ i ∈ s, p i = 1) (mean : ∑ i ∈ s, p i * x i = m) :
    ∑ i ∈ s, p i * (x i - m)^2 + m^2 = ∑ i ∈ s, p i * x i^2 := by
  have h : ∑ i ∈ s, p i * (x i - m)^2 =
      ∑ i ∈ s, (p i*x i^2 - (p i*x i)*(2*m) + p i*m^2) := by
    refine sum_congr rfl fun i _ => ?_
    ring
  rw [h, sum_add_distrib, sum_sub_distrib, ← sum_mul, ← sum_mul, total, mean]
  ring

/-- One Fourier mask sends one equal share per label. The second
quantity records how many controllers are left after the first split. -/
theorem split_mask (j m w : ℝ) (hj : 0 < j) :
    j*(w/j) = w ∧
    m*(w/j) + (j-m)*(w/j) = w ∧
    j*((j-1)*(w/j)) + w = j*w := by
  have he : j*(w/j) = w := mul_div_cancel₀ w (ne_of_gt hj)
  refine ⟨he, ?_, ?_⟩
  · linarith only [he]
  · linarith only [congrArg (fun z : ℝ => (j-1)*z) he]

/-- The number of outside members of a hit mask is at most j-1. -/
theorem outside_factor (m j d w : ℝ) (hm : 1 ≤ m)
    (hj : 1 ≤ j) (hd : j ≤ d) (hw : 0 ≤ w) :
    d*((j-m)*w) ≤ (d-1)*(j*w) := by
  have h : d*(j-m) ≤ (d-1)*j := by
    nlinarith [mul_nonneg (show 0 ≤ d by linarith) (sub_nonneg.mpr hm)]
  simpa only [mul_assoc] using mul_le_mul_of_nonneg_right h hw

/-- Aggregate the budgets of all continuations and the first hits. -/
theorem pool (s : Finset I) (raw kept hit : I → ℝ) (parent : ℝ)
    (node : (∑ i ∈ s, hit i) + (∑ i ∈ s, raw i) = parent)
    (keep : ∀ i ∈ s, kept i ≤ raw i) :
    (∑ i ∈ s, hit i) + (∑ i ∈ s, kept i) ≤ parent := by
  rw [← node]
  exact add_le_add_left (sum_le_sum keep) _

/-- Actual telescoping across any finite number of levels. -/
theorem ledger (charge remain : ℕ → ℝ) (n : ℕ)
    (step : ∀ i, charge i + remain (i+1) ≤ remain i) :
    (∑ i ∈ range n, charge i) + remain n ≤ remain 0 := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [sum_range_succ]
    linarith only [ih, step n]

theorem cost (charge remain : ℕ → ℝ) (n : ℕ)
    (step : ∀ i, charge i + remain (i+1) ≤ remain i)
    (nn : 0 ≤ remain n) :
    ∑ i ∈ range n, charge i ≤ remain 0 := by
  linarith only [nn, ledger charge remain n step]

/-- Charge at depth k+1 is bounded by the remaining degree budget divided by k. -/
theorem tail_bound (E T : ℕ → ℝ) (k : ℕ)
    (step : ∀ i, E i + T (i+1) ≤ T i)
    (noninc : Antitone E) (nn : 0 ≤ T (k+1)) :
    (k : ℝ) * E k + E 0 ≤ T 0 := by
  have h : (∑ _i ∈ range k, E k) ≤ ∑ i ∈ range k, E (i+1) :=
    sum_le_sum fun i hi => noninc (Nat.succ_le_of_lt (mem_range.mp hi))
  have hn : (∑ _i ∈ range k, E k) = (k : ℝ)*E k := by simp
  rw [hn] at h
  have a := cost (fun i => E (i+1)) (fun i => T (i+1)) k
    (fun i => step (i+1)) nn
  exact le_trans (add_le_add_right (h.trans a) (E 0)) (by
    rw [add_comm]; exact step 0)

/-- Counts only the first entry into a fixed list. -/
theorem controller (charge remain : ℕ → ℝ) (n : ℕ) (s : Finset I)
    (inf : I → ℝ) (M : ℝ)
    (step : ∀ i, charge i + remain (i+1) ≤ remain i)
    (nn : 0 ≤ remain n) (cap : remain 0 ≤ ∑ i ∈ s, inf i)
    (maxInf : ∀ i ∈ s, inf i ≤ M) :
    ∑ i ∈ range n, charge i ≤ (s.card : ℝ)*M := by
  calc
    _ ≤ ∑ i ∈ s, inf i := (cost charge remain n step nn).trans cap
    _ ≤ ∑ _i ∈ s, M := sum_le_sum maxInf
    _ = _ := by simp

/-- Equality in the tail forces every intervening layer to have the
same energy, provided their sum is at most the budget. -/
theorem plateau (s : Finset I) (e : I → ℝ) (a : ℝ)
    (floorE : ∀ i ∈ s, a ≤ e i) (tight : ∑ i ∈ s, e i ≤ ∑ _i ∈ s, a) :
    ∀ i ∈ s, e i = a := by
  intro i hi
  by_contra h
  have lt : a < e i := lt_of_le_of_ne (floorE i hi) (Ne.symm h)
  exact (not_lt_of_ge tight) (sum_lt_sum floorE ⟨i, hi, lt⟩)

/-- Sum over actual members of a nonempty Fourier mask, including the
part that enters B immediately. -/
theorem mask_ledger [DecidableEq I] (S B : Finset I) (w : ℝ) (hs : S.Nonempty) :
    (∑ _i ∈ S, w / (S.card : ℝ)) = w ∧
    (∑ _i ∈ S ∩ B, w / (S.card : ℝ)) +
      (∑ _i ∈ S \ B, w / (S.card : ℝ)) = w := by
  have h : (∑ _i ∈ S, w / (S.card : ℝ)) = w := by
    have hp : (0 : ℝ) < S.card := Nat.cast_pos.mpr (card_pos.mpr hs)
    rw [sum_const, nsmul_eq_mul, mul_div_cancel₀ w hp.ne']
  refine ⟨h, ?_⟩
  rw [sum_inter_add_sum_diff]
  exact h

/-- The absolute cost of spending k additional levels. -/
theorem degree_cost (E T : ℕ → ℝ) (k : ℕ) (d V : ℝ)
    (step : ∀ i, E i + T (i+1) ≤ T i) (noninc : Antitone E)
    (nn : 0 ≤ T (k+1)) (first : E 0 = V) (budget : T 0 ≤ d*V) :
    (k : ℝ) * E k ≤ (d-1)*V := by
  linarith only [tail_bound E T k step noninc nn, first, budget]

/-- Scalar postprocessing must be contractive on resampling pairs.
A monotone version of an alternating gate can average it with identity. -/
theorem monotone_mix (a b u v : ℝ) (order : a ≤ b)
    (contract : (v-u)^2 ≤ (b-a)^2) :
    0 ≤ (b+v)/2 - (a+u)/2 ∧ (b+v)/2 - (a+u)/2 ≤ b-a := by
  have h : |v-u| ≤ b-a := le_of_sq_le_sq (by simpa only [sq_abs] using contract)
    (by linarith)
  obtain ⟨hl, hr⟩ := abs_le.mp h
  constructor <;> linarith

end Hierarchy

#print axioms Hierarchy.paired
#print axioms Hierarchy.centered
#print axioms Hierarchy.split_mask
#print axioms Hierarchy.outside_factor
#print axioms Hierarchy.pool
#print axioms Hierarchy.ledger
#print axioms Hierarchy.cost
#print axioms Hierarchy.tail_bound
#print axioms Hierarchy.controller
#print axioms Hierarchy.plateau
#print axioms Hierarchy.mask_ledger
#print axioms Hierarchy.degree_cost
#print axioms Hierarchy.monotone_mix
