import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Collective
open Finset
variable {I : Type}

/-- The spectral split on one mask. -/
theorem split_energy (c t : ℝ) (ht : 0 ≤ t) :
    (c - c / (1+t))^2 + t * (c / (1+t))^2 = c^2 * (t / (1+t)) := by
  have hp : 0 < 1+t := by linarith
  apply mul_right_cancel₀ (pow_ne_zero 2 hp.ne')
  have hc := div_mul_cancel₀ c hp.ne'
  have ht' := div_mul_cancel₀ t hp.ne'
  calc
    _ = (c*(1+t) - c/(1+t)*(1+t))^2 + t*(c/(1+t)*(1+t))^2 := by ring
    _ = c^2 * (t/(1+t)*(1+t)) * (1+t) := by rw [hc, ht']; ring
    _ = _ := by ring

/-- D is squared response on Walsh coefficient vectors. The schedule and
endpoint estimates must hold on all inputs, including the filtered vector. -/
theorem filter_bound (s : Finset I) (c t : I → ℝ) (D : (I → ℝ) → ℝ)
    (ht : ∀ i ∈ s, 0 ≤ t i)
    (split : ∀ x y, D x ≤ 2 * (D (fun i => x i - y i) + D y))
    (contract : ∀ x, D x ≤ ∑ i ∈ s, (x i)^2)
    (replay : ∀ x, D x ≤ ∑ i ∈ s, t i * (x i)^2) :
    D c ≤ 2 * ∑ i ∈ s, (c i)^2 * (t i / (1+t i)) := by
  let g := fun i => c i / (1+t i)
  apply (split c g).trans
  apply mul_le_mul_of_nonneg_left _ (by norm_num : (0:ℝ) ≤ 2)
  apply (add_le_add (contract (fun i => c i - g i)) (replay g)).trans
  rw [← sum_add_distrib]
  exact le_of_eq (sum_congr rfl fun i hi => split_energy _ _ (ht i hi))

theorem miss (p : ℝ) (hq : p ≤ 1) (k : ℕ) :
    (1-p)^k * (1+(k:ℝ)*p) ≤ 1 := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [pow_succ, Nat.cast_succ, mul_assoc]
    apply le_trans _ ih
    apply mul_le_mul_of_nonneg_left _ (pow_nonneg (sub_nonneg.mpr hq) _)
    have hk := mul_nonneg (Nat.cast_nonneg (α := ℝ) k) (sq_nonneg p)
    nlinarith [sq_nonneg p]

theorem rounding (p L : ℝ) (k : ℕ) (hp : 0 ≤ p) (hq : p ≤ 1)
    (hL : 0 ≤ L) (hk : L ≤ (k:ℝ)) :
    L*p/(1+L*p) ≤ 1-(1-p)^k := by
  have h := mul_le_mul_of_nonneg_left
    (add_le_add_right (mul_le_mul_of_nonneg_right hk hp) 1)
    (pow_nonneg (sub_nonneg.mpr hq) k)
  have h' := miss p hq k
  apply (div_le_iff₀ (by linarith [mul_nonneg hL hp] : 0 < 1+L*p)).mpr
  linarith

theorem fixed_comparison (s : Finset I) (c p : I → ℝ) (L D F : ℝ) (k : ℕ)
    (hp : ∀ i ∈ s, 0 ≤ p i) (hq : ∀ i ∈ s, p i ≤ 1)
    (hL : 0 ≤ L) (hk : L ≤ (k:ℝ))
    (filter : D ≤ 2 * ∑ i ∈ s, (c i)^2 * (L*p i / (1+L*p i)))
    (average : (∑ i ∈ s, (c i)^2 * (1-(1-p i)^k)) ≤ 2*F) :
    D ≤ 4*F := by
  have h : (∑ i ∈ s, (c i)^2 * (L*p i / (1+L*p i))) ≤
      ∑ i ∈ s, (c i)^2 * (1-(1-p i)^k) :=
    sum_le_sum fun i hi => mul_le_mul_of_nonneg_left
      (rounding _ _ k (hp i hi) (hq i hi) hL hk) (sq_nonneg _)
  linarith

/-- Renormalizing two independent phase blocks by cosine multiplication. -/
theorem combine (u v : ℝ) : 1-u*v = (1-u)+(1-v)-(1-u)*(1-v) := by ring

theorem loop_score (a b : ℝ) :
    (1-a*b)/2 - (1-a)*(1+b)/4 = (1+a)*(1-b)/4 := by ring

theorem macroscopic (a b : ℝ) (ha : a ≤ 1/4) (hb : -(1/2) ≤ b) :
    3/32 ≤ (1-a)*(1+b)/4 := by
  nlinarith [mul_nonneg (sub_nonneg.mpr ha) (sub_nonneg.mpr hb)]

theorem blocks (m t q : ℝ) (ht : 2 ≤ t) (hs : t ≤ m)
    (hq : 0 ≤ q) (hc : q*t^2 ≤ m^2+t^2) :
    (t+1)*(q*(2*t+3)) ≤ 11*m^2 := by
  have h1 : (t+1)*(2*t+3) ≤ 11/2*t^2 := by nlinarith
  have h2 := mul_le_mul_of_nonneg_left h1 hq
  nlinarith [mul_nonneg (sub_nonneg.mpr hs) (show 0 ≤ m+t by linarith)]

theorem necessary (b B M D m : ℝ) (hc : D ≤ b*B*M)
    (hm : m^2*M ≤ 8) (hB : 0 ≤ b*B) (hd : 3/32 ≤ D) :
    3*m^2 ≤ 256*(b*B) := by
  linarith [mul_le_mul_of_nonneg_left (hd.trans hc) (sq_nonneg m),
    mul_le_mul_of_nonneg_left hm hB]

/-- One comparison from the two operator bounds and the expected
score of a random subflip. No boundedness or degree hypothesis. -/
theorem transfer (s : Finset I) (c p : I → ℝ) (L F : ℝ) (k : ℕ)
    (D : (I → ℝ) → ℝ) (hp : ∀ i ∈ s, 0 ≤ p i) (hq : ∀ i ∈ s, p i ≤ 1)
    (hL : 0 ≤ L) (hk : L ≤ (k:ℝ))
    (split : ∀ x y, D x ≤ 2 * (D (fun i => x i - y i) + D y))
    (contract : ∀ x, D x ≤ ∑ i ∈ s, (x i)^2)
    (replay : ∀ x, D x ≤ ∑ i ∈ s, L*p i * (x i)^2)
    (average : (∑ i ∈ s, (c i)^2 * (1-(1-p i)^k)) ≤ 2*F) :
    D c ≤ 4*F :=
  fixed_comparison s c p L (D c) F k hp hq hL hk
    (filter_bound s c (fun i => L*p i) D
      (fun i hi => mul_nonneg hL (hp i hi)) split contract replay) average

theorem attenuation (s : Finset I) (a : I → ℝ) (r : ℝ)
    (hr : 0 ≤ r) (h : ∀ i ∈ s, |a i| ≤ r) :
    |∏ i ∈ s, a i| ≤ r^s.card := by
  classical
  induction s using Finset.induction_on with
  | empty => simp
  | @insert i s hi ih =>
    rw [prod_insert hi, abs_mul, card_insert_of_not_mem hi, pow_succ, mul_comm _ r]
    exact mul_le_mul (h i (mem_insert_self _ _))
      (ih fun j hj => h j (mem_insert_of_mem hj)) (abs_nonneg _) hr

end Collective

#print axioms Collective.transfer
#print axioms Collective.attenuation

#print axioms Collective.split_energy
#print axioms Collective.filter_bound
#print axioms Collective.miss
#print axioms Collective.rounding
#print axioms Collective.fixed_comparison
#print axioms Collective.combine
#print axioms Collective.loop_score
#print axioms Collective.macroscopic
#print axioms Collective.blocks
#print axioms Collective.necessary
