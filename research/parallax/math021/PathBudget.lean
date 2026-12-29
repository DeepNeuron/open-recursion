import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Transport
open Finset
variable {I J : Type}

/-- The part untouched on a leaf is orthogonal to every touched
component from the same input degree. -/
theorem residual (s : Finset I) (p f g : I → ℝ)
    (orth : ∑ i ∈ s, p i*(f i-g i)*g i = 0) :
    (∑ i ∈ s, p i*(f i-g i)^2) =
      (∑ i ∈ s, p i*f i^2) - (∑ i ∈ s, p i*g i^2) := by
  calc
    _ = ∑ i ∈ s, (p i*f i^2 - p i*g i^2 - 2*(p i*(f i-g i)*g i)) :=
      sum_congr rfl fun i _ => by ring
    _ = _ := by rw [sum_sub_distrib, sum_sub_distrib, ← mul_sum, orth]; ring

theorem side_bound (x y g : ℝ) :
    (x-y)^2 ≤ 2*(x-g)^2 + 2*(y-g)^2 := by
  linarith only [sq_nonneg (x+y-2*g)]

theorem pair_energy (s : Finset I) (p f h g : I → ℝ) (H : ℝ)
    (nn : ∀ i ∈ s, 0 ≤ p i)
    (left : ∑ i ∈ s, p i*(f i-g i)^2 = H)
    (right : ∑ i ∈ s, p i*(h i-g i)^2 = H) :
    (∑ i ∈ s, p i*(f i-h i)^2) ≤ 4*H := by
  calc
    _ ≤ ∑ i ∈ s, (2*(p i*(f i-g i)^2)+2*(p i*(h i-g i)^2)) := by
      refine sum_le_sum fun i hi => ?_
      linarith only [mul_le_mul_of_nonneg_left (side_bound (f i) (h i) (g i)) (nn i hi)]
    _ = _ := by rw [sum_add_distrib, ← mul_sum, ← mul_sum, left, right]; ring

theorem levels (t : Finset J) (a : J → ℝ) :
    (∑ j ∈ t, a j)^2 ≤ (t.card : ℝ) * ∑ j ∈ t, (a j)^2 := by
  simpa using (sum_mul_sq_le_sq_mul_sq t (fun _ => (1:ℝ)) a)

/-- The same estimate works for spectral levels and first-hit rounds. -/
theorem aggregate (s : Finset I) (t : Finset J) (p : I → ℝ)
    (diff : I → J → ℝ) (H : J → ℝ)
    (nn : ∀ i ∈ s, 0 ≤ p i)
    (bound : ∀ j ∈ t, ∑ i ∈ s, p i * (diff i j)^2 ≤ 4*H j) :
    (∑ i ∈ s, p i*(∑ j ∈ t, diff i j)^2) ≤
      (t.card : ℝ)*(4*∑ j ∈ t, H j) := by
  calc
    _ ≤ ∑ i ∈ s, (t.card : ℝ)*(∑ j ∈ t, p i*(diff i j)^2) := by
      refine sum_le_sum fun i hi => ?_
      rw [← mul_sum, mul_left_comm]
      exact mul_le_mul_of_nonneg_left (levels t (diff i)) (nn i hi)
    _ ≤ _ := by
      rw [← mul_sum, sum_comm, mul_sum (a := (4:ℝ))]
      exact mul_le_mul_of_nonneg_left (sum_le_sum bound) (Nat.cast_nonneg _)

/-- A single hit needs at least one incidence. -/
theorem replay (s : Finset I) (t : Finset J) (w q : I → ℝ) (a : I → J → ℝ)
    (nn : ∀ i ∈ s, 0 ≤ w i) (cover : ∀ i ∈ s, q i ≤ ∑ j ∈ t, a i j) :
    (∑ i ∈ s, w i*q i) ≤ ∑ j ∈ t, ∑ i ∈ s, w i*a i j := by
  rw [sum_comm]
  exact sum_le_sum fun i hi => by
    rw [← mul_sum]
    exact mul_le_mul_of_nonneg_left (cover i hi) (nn i hi)

theorem budget (B M V d R c D r : ℝ) (hm : 0 ≤ M) (hv : 0 < V)
    (hr : 0 ≤ r) (cost : B*V ≤ c*d^2)
    (ratio : R*V^2 = d^2*M) (bound : D ≤ r*(B*M)) :
    D ≤ r*c*R*V := by
  apply le_of_mul_le_mul_right _ hv
  linarith only [mul_le_mul_of_nonneg_right bound hv.le,
    mul_le_mul_of_nonneg_right cost (mul_nonneg hr hm), congrArg (fun z => r*c*z) ratio]

theorem concentration (a b c η : ℝ) (gap : η ≤ a+b) (tail : b ≤ η/2)
    (cost : a^2 ≤ c) (pos : 0 ≤ η) : η^2 ≤ 4*c := by
  have h : η ≤ 2*a := by linarith
  linarith only [mul_self_le_mul_self pos h, cost]

/-- Adding a binary parent to two independent subtrees doubles the
second moment and adds two for the new contrast. -/
theorem tree_step (n v : ℝ) (old : v = 3*n-2) :
    2*v+2 = 3*(2*n)-2 := by linarith

theorem control_step (n v : ℝ) (old : n*(3-v) = 1) :
    (2*n)*(3-(2+(v-1)/2)) = 1 := by linarith

theorem loop (h : ℝ) : (h+1)^2+(h-1)^2 = 2*h^2+2 := by ring

theorem amplification (h M : ℝ) (cap : M ≤ 3) :
    (h+1)*((h+1)*M) ≤ 3*(h+1)^2 := by
  linarith only [mul_le_mul_of_nonneg_left cap (sq_nonneg (h+1))]

/-- The two orientations have equal square and opposite linear term. -/
noncomputable def landscape (y : ℝ) : ℝ := 1 - (8*y-1)^2/81

theorem reflection (y : ℝ) :
    (landscape y - landscape (-y))^2/4 = (16/81)^2*y^2 := by
  unfold landscape
  ring

theorem outer_wells (y : ℝ) (away : y ≤ -1/4 ∨ 1/4 ≤ y) :
    landscape y ≤ 80/81 := by
  unfold landscape
  rcases away with h|h
  · nlinarith [sq_nonneg (y+1/4)]
  · nlinarith [sq_nonneg (y-1/4)]

theorem crossing (u v : ℝ) (left : 8*u ≤ 1) (right : 1 ≤ 8*v)
    (small : 3*(v-u)^2 ≤ 1/16) :
    242/243 ≤ landscape u ∨ 242/243 ≤ landscape v := by
  unfold landscape
  rcases le_total (1-8*u) (8*v-1) with h|h
  · left
    have l : 1-8*u ≤ 4*(v-u) := by linarith
    linarith only [mul_self_le_mul_self (by linarith : 0 ≤ 1-8*u) l, small]
  · right
    have l : 8*v-1 ≤ 4*(v-u) := by linarith
    linarith only [mul_self_le_mul_self (by linarith : 0 ≤ 8*v-1) l, small]

theorem threshold_mass (p v : ℝ) (var : 5/36 ≤ v)
    (split : v ≤ 1/16+(15/16)*(2*p)) : 11/270 ≤ p := by linarith

/-- Subtract a common background with known second moment. -/
theorem read_moment (s : Finset I) (p total outside : I → ℝ) (n B : ℝ)
    (full : ∑ i ∈ s, p i * (total i)^2 = n)
    (rest : ∑ i ∈ s, p i * (outside i)^2 = n-B)
    (ortho : ∑ i ∈ s, p i*(total i-outside i)*outside i = 0) :
    ∑ i ∈ s, p i*(total i-outside i)^2 = B := by
  rw [residual s p total outside ortho, full, rest]
  ring

/-- Uniformly random outside coordinates leave a budget B for each
read magnetization. The endpoint response is at most L squared times B. -/
theorem read_cost (s : Finset I) (p x y g f h : I → ℝ) (L B : ℝ)
    (nn : ∀ i ∈ s, 0 ≤ p i)
    (left : ∑ i ∈ s, p i*(x i-g i)^2 = B)
    (right : ∑ i ∈ s, p i*(y i-g i)^2 = B)
    (lip : ∀ i ∈ s, (f i-h i)^2 ≤ L^2*(x i-y i)^2) :
    (∑ i ∈ s, p i*(f i-h i)^2) ≤ 4*(L^2*B) := by
  calc
    _ ≤ ∑ i ∈ s, L^2*(p i*(x i-y i)^2) := by
      refine sum_le_sum fun i hi => ?_
      rw [mul_left_comm]
      exact mul_le_mul_of_nonneg_left (lip i hi) (nn i hi)
    _ ≤ _ := by
      rw [← mul_sum]
      linarith only [mul_le_mul_of_nonneg_left (pair_energy s p x y g B nn left right)
        (sq_nonneg L)]

theorem schedule_gap (h : ℝ) :
    (2*h^2+2)-(h+1)^2 = (h-1)^2 := by ring

theorem limit_moments (second fourth wave : ℝ) (lo : 1/4 ≤ second)
    (hi : fourth ≤ 1/3) (sine : second-fourth/3 ≤ wave) :
    5/36 ≤ wave := by linarith

/-- The phase change is measured in half turns. -/
theorem routed_phase (w z B y t : ℝ) (change : w-z = 2*B*y)
    (scale : 2*t*B = 1) : t*w-t*z = y := by
  linarith only [congrArg (fun a => t*a) change, congrArg (fun a => a*y) scale]

theorem antipodal (s : Finset I) (p f g : I → ℝ)
    (opposite : ∀ i ∈ s, g i = -f i) :
    (∑ i ∈ s, p i * (f i-g i)^2) = 4 * ∑ i ∈ s, p i * (f i)^2 := by
  rw [mul_sum]
  refine sum_congr rfl fun i hi => ?_
  rw [opposite i hi]
  ring

/-- A Lipschitz readout transfers the unscaled influence cap. -/
theorem phase_cost (s : Finset I) (p x y f g : I → ℝ) (t B C : ℝ)
    (nn : ∀ i ∈ s, 0 ≤ p i)
    (cap : (∑ i ∈ s, p i*(x i-y i)^2) ≤ 12)
    (lip : ∀ i ∈ s, (f i-g i)^2 ≤ t^2*(x i-y i)^2)
    (scale : 2*t*B = C) :
    B^2 * (∑ i ∈ s, p i*(f i-g i)^2) ≤ 3*C^2 := by
  have h : (∑ i ∈ s, p i*(f i-g i)^2) ≤ t^2*12 := by
    calc
      _ ≤ ∑ i ∈ s, t^2*(p i*(x i-y i)^2) := by
        refine sum_le_sum fun i hi => ?_
        rw [mul_left_comm]
        exact mul_le_mul_of_nonneg_left (lip i hi) (nn i hi)
      _ ≤ _ := by rw [← mul_sum]; exact mul_le_mul_of_nonneg_left cap (sq_nonneg t)
  rw [← scale]
  linarith only [mul_le_mul_of_nonneg_left h (sq_nonneg B)]

end Transport

#print axioms Transport.residual
#print axioms Transport.side_bound
#print axioms Transport.pair_energy
#print axioms Transport.levels
#print axioms Transport.aggregate
#print axioms Transport.replay
#print axioms Transport.budget
#print axioms Transport.concentration
#print axioms Transport.tree_step
#print axioms Transport.control_step
#print axioms Transport.loop
#print axioms Transport.amplification
#print axioms Transport.reflection
#print axioms Transport.outer_wells
#print axioms Transport.crossing
#print axioms Transport.threshold_mass
#print axioms Transport.read_moment
#print axioms Transport.read_cost
#print axioms Transport.schedule_gap
#print axioms Transport.limit_moments
#print axioms Transport.routed_phase
#print axioms Transport.antipodal
#print axioms Transport.phase_cost
