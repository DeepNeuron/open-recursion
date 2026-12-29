import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace RankSum
open Finset

/-- The transfer of root-mean-square derivatives has a factor strictly
below one in the squared energy, since the rank size doubles. -/
theorem energy_step (n a b m : ℝ) (hn : 0 ≤ n) (ha : 0 ≤ a)
    (h : a ≤ b+3*m) :
    n*a^2 ≤ 3/4*(2*n*b^2)+32*n*m^2 := by
  have h1 : a^2 ≤ 3/2*b^2+32*m^2 := by
    nlinarith [mul_self_le_mul_self ha h, sq_nonneg (b-6*m), sq_nonneg m]
  linarith [mul_le_mul_of_nonneg_left h1 hn]

/-- A small charge fits into either the increasing or decreasing
part of a bounded telescoping potential. -/
theorem charge (x y L : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y)
    (hL : 0 ≤ L) (h : x*y ≤ (2048*L)^2) :
    min x y ≤ min (2*x) (4096*L) - min x (4096*L) +
      (min (2*y) (4096*L) - min y (4096*L)) := by
  have rising : ∀ z : ℝ, 0 ≤ z → min z (4096*L) ≤ min (2*z) (4096*L) :=
    fun z hz => min_le_min (by linarith) (le_refl _)
  by_cases small : x ≤ 2048*L
  · rw [min_eq_left (show 2*x ≤ 4096*L by linarith),
        min_eq_left (show x ≤ 4096*L by linarith)]
    linarith [min_le_left x y, rising y hy]
  · have small' : y ≤ 2048*L := by
      by_contra! big
      have hp := mul_lt_mul_of_pos_left big (show 0 < x by linarith)
      have hs := mul_lt_mul_of_pos_right (lt_of_not_ge small) (show 0 < y by linarith)
      nlinarith [mul_nonneg (show 0 ≤ x-2048*L by linarith)
        (show 0 ≤ y-2048*L by linarith)]
    rw [min_eq_left (show 2*y ≤ 4096*L by linarith),
        min_eq_left (show y ≤ 4096*L by linarith)]
    linarith [min_le_right x y, rising x hx]

theorem geometric (t : ℕ) (x y : ℕ → ℝ) (L : ℝ) (hL : 0 ≤ L)
    (hx : ∀ i, 0 ≤ x i) (hy : ∀ i, 0 ≤ y i)
    (up : ∀ i, x (i+1) = 2*x i) (down : ∀ i, 2*y (i+1) = y i)
    (prod : ∀ i, x i*y i ≤ (2048*L)^2) :
    (∑ i ∈ range (t+1), min (x i) (y i)) ≤ 8192*L := by
  let p := fun i => min (x i) (4096*L) - min (2*y i) (4096*L)
  have h : ∀ i, min (x i) (y i) ≤ p (i+1) - p i := by
    intro i
    dsimp [p]
    rw [up, down]
    linarith [charge _ _ _ (hx i) (hy i) hL (prod i)]
  apply le_trans (sum_le_sum (s := range (t+1)) fun i _ => h i)
  rw [sum_range_sub]
  have lower : ∀ i, -(4096*L) ≤ p i := by
    intro i
    dsimp [p]
    linarith [le_min (hx i) (show 0 ≤ 4096*L by linarith),
      min_le_right (2*y i) (4096*L)]
  have upper : ∀ i, p i ≤ 4096*L := by
    intro i
    dsimp [p]
    linarith [min_le_right (x i) (4096*L), le_min
      (show 0 ≤ 2*y i by linarith [hy i]) (show 0 ≤ 4096*L by linarith)]
  linarith [lower 0, upper (t+1)]

theorem absorb (t : ℕ) (a p : ℕ → ℝ)
    (zero : 0 ≤ a 0) (last : a t ≤ p t)
    (step : ∀ i < t, a i ≤ 3/4*a (i+1)+p i) :
    (∑ i ∈ range (t+1), a i) ≤ 4*(∑ i ∈ range (t+1), p i) := by
  have hs := sum_le_sum (s := range t) fun i hi => step i (mem_range.mp hi)
  rw [sum_add_distrib, ← mul_sum] at hs
  have hh := sum_range_succ' a t
  have ha := sum_range_succ a t
  have hp := sum_range_succ p t
  linarith

theorem conditional_bound (t : ℕ) (a p : ℕ → ℝ) (W L : ℝ)
    (nn : ∀ i, 0 ≤ a i) (pn : ∀ i, 0 ≤ p i) (last : a t ≤ p t)
    (step : ∀ i < t, a i ≤ 3/4*a (i+1)+p i)
    (winner : W ≤ 3/2*a 0 + p 0)
    (total : (∑ i ∈ range (t+1), p i) ≤ 8192*L) :
    W + (∑ i ∈ range (t+1), a i) ≤ 90112*L := by
  have ha := sum_range_succ' a t
  have hp := sum_range_succ' p t
  have h1 : 0 ≤ ∑ i ∈ range t, a (i+1) := sum_nonneg fun i _ => nn _
  have h2 : 0 ≤ ∑ i ∈ range t, p (i+1) := sum_nonneg fun i _ => pn _
  linarith [absorb t a p (nn 0) last step]

theorem song_yue (eta V d m M E : ℝ)
    (he : 0 ≤ eta*V) (data : eta*V ≤ E) (hm : M = m^2)
    (bound : E ≤ 90112*(d*m)) :
    eta^2*V^2 ≤ 90112^2*d^2*M := by
  rw [hm]
  nlinarith [mul_self_le_mul_self he (data.trans bound)]

end RankSum

#print axioms RankSum.energy_step
#print axioms RankSum.charge
#print axioms RankSum.geometric
#print axioms RankSum.absorb
#print axioms RankSum.conditional_bound
#print axioms RankSum.song_yue
