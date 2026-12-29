import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Replay
open Finset
variable {I : Type}

/-- Only a one-sided bound on diagonal reconstruction is needed. -/
theorem row_cover (s : Finset I) (a c : I → ℝ) (y err : ℝ)
    (pos : ∀ j ∈ s, 0 ≤ a j) (coeff : ∀ j ∈ s, c j ≤ 1)
    (approx : y ≤ err + ∑ j ∈ s, c j * a j) :
    y ≤ err + ∑ j ∈ s, a j := by
  refine approx.trans (add_le_add_left (sum_le_sum ?_) _)
  intro j hj
  simpa using mul_le_mul_of_nonneg_right (coeff j hj) (pos j hj)

/-- A compressed diagonal implies a large fixed column, even for an
approximate certificate or a nonuniform distribution over lists. -/
theorem trace_bound (rows chosen : Finset I) (A : I → I → ℝ)
    (err : I → ℝ) (q : ℝ)
    (cover : ∀ i ∈ rows, A i i ≤ err i + ∑ j ∈ chosen, A i j)
    (capacity : ∀ j ∈ chosen, ∑ i ∈ rows, A i j ≤ q) :
    ∑ i ∈ rows, A i i ≤ (∑ i ∈ rows, err i) + (chosen.card : ℝ)*q := by
  calc
    _ ≤ ∑ i ∈ rows, (err i + ∑ j ∈ chosen, A i j) := sum_le_sum cover
    _ = (∑ i ∈ rows, err i) + ∑ j ∈ chosen, ∑ i ∈ rows, A i j := by
      rw [sum_add_distrib, sum_comm (s := rows) (t := chosen)]
    _ ≤ (∑ i ∈ rows, err i) + ∑ _j ∈ chosen, q :=
      add_le_add_left (sum_le_sum capacity) _
    _ = _ := by simp

theorem extract (rows chosen : Finset I) (A c : I → I → ℝ) (err : I → ℝ)
    (nonempty : chosen.Nonempty)
    (pos : ∀ i ∈ rows, ∀ j ∈ chosen, 0 ≤ A i j)
    (coeff : ∀ i ∈ rows, ∀ j ∈ chosen, c i j ≤ 1)
    (approx : ∀ i ∈ rows, A i i ≤ err i + ∑ j ∈ chosen, c i j * A i j) :
    ∃ j ∈ chosen, ∑ i ∈ rows, A i i ≤ (∑ i ∈ rows, err i) +
      (chosen.card : ℝ)*(∑ i ∈ rows, A i j) := by
  obtain ⟨j, hj, best⟩ := exists_max_image chosen (fun k => ∑ i ∈ rows, A i k) nonempty
  refine ⟨j, hj, trace_bound rows chosen A err _ ?_ best⟩
  exact fun i hi => row_cover chosen (A i) (c i) _ _ (pos i hi)
    (coeff i hi) (approx i hi)

/-- If every label is matched to its unique partner, a certificate
missing any column must pay for its diagonal entry. -/
theorem diagonal_charge (s : Finset I) (a : I → ℝ) (i : I) (e : ℝ)
    (miss : i ∉ s) (disjoint : ∀ j, i ≠ j → a j = 0)
    (cover : a i ≤ e + ∑ j ∈ s, a j) : a i ≤ e := by
  have z : ∑ j ∈ s, a j = 0 := sum_eq_zero fun j hj =>
    disjoint j (fun he => miss (he.symm ▸ hj))
  simpa only [z, add_zero] using cover

/-- All scores are unnormalized. Translate the replay witness to influence. -/
theorem transfer (p e r d q K M : ℝ)
    (adapt : p ≤ e + r*q) (fixed : d*q ≤ (d-1)*(K*M))
    (hd : 1 ≤ d) (hr : 0 ≤ r) :
    d*(p-e) ≤ r*(d-1)*K*M := by
  have h := mul_le_mul_of_nonneg_left (show p-e ≤ r*q by linarith)
    (show 0 ≤ d by linarith)
  linarith only [h, mul_le_mul_of_nonneg_left fixed hr]

/-- Clearance of denominators for K V ≤ 2 d² and R V² = d² M. -/
theorem song_scale (p e r q V K d M R : ℝ)
    (adapt : p*V ≤ e*V+r*q) (fixed : q ≤ K*M)
    (budget : K*V ≤ 2*d^2) (ratio : R*V^2 = d^2*M)
    (hv : 0 < V) (hr : 0 ≤ r) (hm : 0 ≤ M) :
    p ≤ e+2*r*R := by
  have h : (p-e)*V ≤ r*(K*M) := by
    linarith only [adapt, mul_le_mul_of_nonneg_left fixed hr]
  have a := mul_le_mul_of_nonneg_right h hv.le
  have b := mul_le_mul_of_nonneg_left budget (mul_nonneg hr hm)
  have c := congrArg (fun z : ℝ => 2*r*z) ratio
  apply le_of_mul_le_mul_right _ (pow_pos hv 2)
  ring_nf at a b c ⊢
  linarith only [a,b,c]

/-- Exact degree-two saturation after clearing the width denominators. -/
theorem saturation (m V tail : ℝ) (hm : 0 < m)
    (variance : m^2*V = 1) (energy : m^3*tail = 1) :
    m*tail = V := by
  apply mul_left_cancel₀ (pow_ne_zero 2 hm.ne')
  linarith only [variance, energy]

/-- Values on the alternating grid, before piecewise-linear extension. -/
theorem alternating (u v b : ℝ) (hu : u = b ∨ u = -b) (hv : v = b ∨ v = -b) :
    (u-v)^2 ≤ (2*b)^2 := by
  rcases hu with hu|hu <;> rcases hv with hv|hv <;> rw [hu, hv] <;> nlinarith [sq_nonneg b]

/-- For positive signed magnitude above the threshold the gate is affine. -/
theorem soft_active (x a : ℝ) (ha : 0 ≤ a) (h : a ≤ x) :
    max (x-a) 0 + min (x+a) 0 = x-a ∧
    max (-x-a) 0 + min (-x+a) 0 = -(x-a) := by
  rw [max_eq_left (by linarith : 0 ≤ x-a), min_eq_right (by linarith : 0 ≤ x+a),
      max_eq_right (by linarith : -x-a ≤ 0), min_eq_left (by linarith : -x+a ≤ 0)]
  constructor <;> ring

end Replay

#print axioms Replay.row_cover
#print axioms Replay.trace_bound
#print axioms Replay.extract
#print axioms Replay.diagonal_charge
#print axioms Replay.transfer
#print axioms Replay.song_scale
#print axioms Replay.saturation
#print axioms Replay.alternating
#print axioms Replay.soft_active
