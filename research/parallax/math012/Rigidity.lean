import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Rigidity
open Finset

noncomputable def soft (a x : ℝ) := max (x-a) 0 + min (x+a) 0

theorem soft_order (a x y : ℝ) (ha : 0 ≤ a) (h : x ≤ y) :
    0 ≤ soft a y - soft a x ∧ soft a y - soft a x ≤ y - x := by
  unfold soft
  rcases le_total (x-a) 0 with hx|hx
  · rw [max_eq_right hx]
    rcases le_total (x+a) 0 with hu|hu
    · rw [min_eq_left hu]
      rcases le_total (y-a) 0 with hy|hy
      · rw [max_eq_right hy]
        rcases le_total (y+a) 0 with hv|hv
        · rw [min_eq_left hv]; constructor <;> linarith
        · rw [min_eq_right hv]; constructor <;> linarith
      · rw [max_eq_left hy, min_eq_right (by linarith : 0 ≤ y+a)]
        constructor <;> linarith
    · rw [min_eq_right hu, min_eq_right (by linarith : 0 ≤ y+a)]
      rcases le_total (y-a) 0 with hy|hy
      · rw [max_eq_right hy]; constructor <;> linarith
      · rw [max_eq_left hy]; constructor <;> linarith
  · rw [max_eq_left hx, min_eq_right (by linarith : 0 ≤ x+a),
        max_eq_left (by linarith : 0 ≤ y-a), min_eq_right (by linarith : 0 ≤ y+a)]
    constructor <;> linarith

theorem contract (a x y : ℝ) (ha : 0 ≤ a) :
    (soft a x - soft a y)^2 ≤ (x-y)^2 := by
  rcases le_total x y with h|h
  · obtain ⟨hn, hb⟩ := soft_order a x y ha h
    nlinarith only [mul_self_le_mul_self hn hb]
  · obtain ⟨hn, hb⟩ := soft_order a y x ha h
    nlinarith only [mul_self_le_mul_self hn hb]

theorem clip_cost (a x : ℝ) (ha : 0 ≤ a) :
    (x - soft a x)^2 ≤ a * |x| := by
  unfold soft
  rcases le_total (x-a) 0 with h|h
  · rw [max_eq_right h]
    rcases le_total (x+a) 0 with k|k
    · rw [min_eq_left k, abs_of_nonpos (by linarith : x ≤ 0)]
      nlinarith
    · rw [min_eq_right k]
      rcases le_total x 0 with q|q
      · rw [abs_of_nonpos q]
        nlinarith
      · rw [abs_of_nonneg q]
        nlinarith
  · rw [max_eq_left h, min_eq_right (by linarith : 0 ≤ x+a),
        abs_of_nonneg (by linarith : 0 ≤ x)]
    nlinarith

variable {I E Ω : Type}

theorem clip_budget (s : Finset I) (p x : I → ℝ) (a L : ℝ)
    (ha : 0 ≤ a) (hp : ∀ i ∈ s, 0 ≤ p i)
    (hl : ∑ i ∈ s, p i * |x i| ≤ L) :
    ∑ i ∈ s, p i * (x i - soft a (x i))^2 ≤ a*L := by
  calc
    _ ≤ ∑ i ∈ s, a * (p i * |x i|) := by
      refine sum_le_sum fun i hi => ?_
      exact (mul_le_mul_of_nonneg_left (clip_cost a (x i) ha) (hp i hi)).trans_eq
        (by ring)
    _ ≤ _ := by rw [← mul_sum]; exact mul_le_mul_of_nonneg_left hl ha

theorem pair_loss (x y u v : ℝ) :
    (x-y)^2 ≤ 2*(u-v)^2 + 2*((x-u)-(y-v))^2 := by
  linarith only [sq_nonneg ((x-y)-2*(u-v))]

theorem abs_contract (x y : ℝ) : (|x|-|y|)^2 ≤ (x-y)^2 := by
  rcases le_total x 0 with h|h <;> rcases le_total y 0 with k|k
  · rw [abs_of_nonpos h, abs_of_nonpos k]; exact le_of_eq (by ring)
  · rw [abs_of_nonpos h, abs_of_nonneg k]; nlinarith
  · rw [abs_of_nonneg h, abs_of_nonpos k]; nlinarith
  · rw [abs_of_nonneg h, abs_of_nonneg k]

/-- A row conditioned on one fiber, with normalized weights. -/
theorem fiber (s : Finset I) (p x : I → ℝ) (m : ℝ)
    (hp : ∑ i ∈ s, p i = 1) (hm : ∑ i ∈ s, p i * x i = m) :
    ∑ i ∈ s, p i * (x i - m)^2 = (∑ i ∈ s, p i * x i ^ 2) - m^2 := by
  calc
    _ = ∑ i ∈ s, (p i*x i^2 - (p i*x i)*(2*m) + p i*m^2) := by
      refine sum_congr rfl fun i _ => ?_
      ring
    _ = _ := by rw [sum_add_distrib, sum_sub_distrib, ← sum_mul, ← sum_mul, hp, hm]; ring

/-- A weighted edge is seen when a controller is selected and the target is outside. -/
noncomputable def readout (w : ℝ) (onEdge : Prop) [Decidable onEdge] : ℝ :=
  if onEdge then w else 0

/-- An edge with a witnessing controller has at least a quarter chance of being read.
The pair premise is the only probabilistic input. No joint independence is needed. -/
theorem witness (s : Finset Ω) (p : Ω → ℝ) (hit out selected : Ω → Prop)
    [DecidablePred hit] [DecidablePred out] [DecidablePred selected]
    (hp : ∀ x ∈ s, 0 ≤ p x)
    (pair : 1 ≤ 4 * ∑ x ∈ s, readout (p x) (selected x ∧ out x))
    (sub : ∀ x ∈ s, selected x → hit x) :
    1 ≤ 4 * ∑ x ∈ s, readout (p x) (hit x ∧ out x) := by
  apply pair.trans
  apply mul_le_mul_of_nonneg_left _ (by norm_num)
  refine sum_le_sum fun x hx => ?_
  by_cases h : selected x ∧ out x
  · have k : hit x ∧ out x := ⟨sub x hx h.1, h.2⟩
    unfold readout
    rw [if_pos h, if_pos k]
  · unfold readout
    rw [if_neg h]
    split
    · exact hp x hx
    · exact le_rfl

/-- Average over all thinning outcomes before choosing one common subset. -/
theorem quarter (edges : Finset E) (s : Finset Ω) (p : Ω → ℝ)
    (w : E → ℝ) (b : Ω → E → ℝ)
    (hw : ∀ i ∈ edges, 0 ≤ w i)
    (chance : ∀ i ∈ edges, 1 ≤ 4 * ∑ x ∈ s, p x * b x i) :
    ∑ i ∈ edges, w i ≤ 4 * ∑ x ∈ s, p x * ∑ i ∈ edges, w i * b x i := by
  calc
    _ ≤ ∑ i ∈ edges, 4 * ∑ x ∈ s, p x * (w i * b x i) := by
      refine sum_le_sum fun i hi => ?_
      have h := mul_le_mul_of_nonneg_left (chance i hi) (hw i hi)
      rw [mul_one] at h
      apply h.trans_eq
      rw [← mul_assoc, mul_sum, mul_sum]
      refine sum_congr rfl fun x _ => ?_
      ring
    _ = _ := by
      rw [← mul_sum, sum_comm]
      simp only [mul_sum]

theorem one_list (s : Finset Ω) (p v : Ω → ℝ) (a : ℝ)
    (hp : ∀ x ∈ s, 0 ≤ p x) (mass : ∑ x ∈ s, p x = 1)
    (bound : a ≤ 4 * ∑ x ∈ s, p x * v x) :
    ∃ x ∈ s, a ≤ 4 * v x := by
  obtain ⟨x, hx⟩ : s.Nonempty := by
    by_contra h
    rw [not_nonempty_iff_eq_empty.mp h, sum_empty] at mass
    norm_num at mass
  obtain ⟨z, hz, best⟩ := exists_max_image s v ⟨x,hx⟩
  refine ⟨z, hz, bound.trans ?_⟩
  apply mul_le_mul_of_nonneg_left _ (by norm_num)
  calc
    _ ≤ ∑ y ∈ s, p y * v z := sum_le_sum fun y hy =>
      mul_le_mul_of_nonneg_left (best y hy) (hp y hy)
    _ = _ := by rw [← sum_mul, mass, one_mul]

theorem mask_share (j m w : ℝ) (hj : 2 ≤ j) (hm : 1 ≤ m) (hu : m ≤ j)
    (hw : 0 ≤ w) : 0 ≤ (j-m)*w ∧ (j-m)*w ≤ j*w ∧
      (m = 1 → j*w ≤ 2*((j-m)*w)) := by
  refine ⟨mul_nonneg (sub_nonneg.mpr hu) hw, ?_, ?_⟩
  · exact mul_le_mul_of_nonneg_right (by linarith) hw
  · intro h
    rw [← mul_assoc]
    exact mul_le_mul_of_nonneg_right (by linarith) hw

theorem outside_thinning (j m p w : ℝ) (hj : 2 ≤ j) (_hm : 1 ≤ m)
    (hu : m ≤ j) (hw : 0 ≤ w)
    (miss : (m = 1 ∧ p = 1/2) ∨ (2 ≤ m ∧ p ≤ 1/4)) :
    j*w ≤ 4*((j*(1-p) - m/2)*w) := by
  rw [← mul_assoc]
  apply mul_le_mul_of_nonneg_right _ hw
  rcases miss with ⟨h,rfl⟩ | ⟨_,hp⟩
  · linarith
  · nlinarith

theorem stable (s : Finset I) (a : I → ℝ) (m L : ℝ)
    (hm : 0 ≤ m) (lo : ∀ i ∈ s, 0 ≤ a i) (hi : ∀ i ∈ s, a i ≤ m)
    (h : ∑ i ∈ s, a i ≤ L) :
    ∑ i ∈ s, a i ^ 2 ≤ m*L := by
  calc
    _ ≤ ∑ i ∈ s, m*a i := by
      refine sum_le_sum fun i hmem => ?_
      rw [sq]
      exact mul_le_mul_of_nonneg_right (hi i hmem) (lo i hmem)
    _ ≤ _ := by rw [← mul_sum]; exact mul_le_mul_of_nonneg_left h hm

theorem global_switch (V stableMass D C loss price : ℝ)
    (account : V = stableMass + D) (hs : stableMass ≤ 2*price)
    (softened : D ≤ 2*C + 2*loss) (hl : 4*loss ≤ V) :
    V ≤ 4*C + 4*price := by
  linarith

theorem rigidity (D H L C W : ℝ) (hd : H ≤ 4*D)
    (softened : D ≤ 2*C + 2*L) (small : L ≤ W) :
    H ≤ 8*C + 8*W := by
  linarith

theorem retained (x a : ℝ) (ha : 0 ≤ a) :
    x^2 ≤ soft a x ^ 2 + 2*a*|x| := by
  unfold soft
  rcases le_total (x-a) 0 with h|h
  · rw [max_eq_right h]
    rcases le_total (x+a) 0 with k|k
    · rw [min_eq_left k, abs_of_nonpos (by linarith : x ≤ 0)]
      nlinarith [sq_nonneg a]
    · rw [min_eq_right k]
      rcases le_total x 0 with q|q
      · rw [abs_of_nonpos q]
        nlinarith
      · rw [abs_of_nonneg q]
        nlinarith
  · rw [max_eq_left h, min_eq_right (by linarith : 0 ≤ x+a),
        abs_of_nonneg (by linarith : 0 ≤ x)]
    nlinarith [sq_nonneg a]

theorem magnitude_cut (V energy baseline allMass output price : ℝ)
    (keep : V ≤ 2*energy) (var : energy = baseline + allMass)
    (mean : baseline ≤ 2*price) (thin : allMass ≤ 4*output) :
    V ≤ 4*price + 8*output := by
  linarith

theorem influence_budget (s : Finset I) (w : I → ℝ) (M H D : ℝ)
    (each : ∀ i ∈ s, w i ≤ M)
    (hit : H ≤ ∑ i ∈ s, w i) (cut : D ≤ H) :
    D ≤ (s.card : ℝ)*M := by
  calc
    D ≤ ∑ i ∈ s, w i := cut.trans hit
    _ ≤ ∑ _i ∈ s, M := sum_le_sum each
    _ = _ := by simp

theorem budget_barrier (V R m b D : ℝ)
    (price : V ≤ 4*m + 8*D) (cap : D ≤ b*R) :
    V - 4*m ≤ 8*b*R := by
  linarith

theorem live_replay (V R a cost live replay M budget : ℝ)

    (liveLoss : V-live ≤ a*cost) (price : a*cost ≤ V/2)
    (paid : replay ≤ M*budget) (limit : M*budget ≤ 8*V*R) :
    V ≤ 2*live ∧ replay ≤ 8*V*R := by
  constructor <;> linarith

end Rigidity
#print axioms Rigidity.soft_order
#print axioms Rigidity.contract
#print axioms Rigidity.clip_cost
#print axioms Rigidity.clip_budget
#print axioms Rigidity.pair_loss
#print axioms Rigidity.abs_contract
#print axioms Rigidity.fiber
#print axioms Rigidity.witness
#print axioms Rigidity.quarter
#print axioms Rigidity.one_list
#print axioms Rigidity.mask_share
#print axioms Rigidity.outside_thinning
#print axioms Rigidity.stable
#print axioms Rigidity.global_switch
#print axioms Rigidity.rigidity
#print axioms Rigidity.retained
#print axioms Rigidity.magnitude_cut
#print axioms Rigidity.influence_budget
#print axioms Rigidity.budget_barrier
#print axioms Rigidity.live_replay
