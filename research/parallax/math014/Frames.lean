import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Frames
open Finset
variable {I J L : Type}

/-- Restrict the first vector to its support before using Cauchy. -/
theorem support_cs (s t : Finset I) (a b : I → ℝ)
    (sub : t ⊆ s) (zero : ∀ i ∈ s, i ∉ t → a i = 0) :
    (∑ i ∈ s, a i * b i)^2 ≤ (∑ i ∈ s, a i^2) * ∑ i ∈ t, b i^2 := by
  have dot : ∑ i ∈ t, a i * b i = ∑ i ∈ s, a i * b i :=
    sum_subset sub fun i hi hn => by rw [zero i hi hn, zero_mul]
  have norm : ∑ i ∈ t, a i^2 = ∑ i ∈ s, a i^2 :=
    sum_subset sub fun i hi hn => by rw [zero i hi hn]; norm_num
  rw [← dot, ← norm]
  exact sum_mul_sq_le_sq_mul_sq t a b

/-- Sum squared row overlaps. H may be any bound on the witness mass
in one support, for example the sum of the K largest column masses. -/
theorem purity (rows : Finset I) (cols : Finset J) (a : I → J → ℝ)
    (supp : I → Finset J) (H : ℝ)
    (sub : ∀ i ∈ rows, supp i ⊆ cols)
    (zero : ∀ i ∈ rows, ∀ j ∈ cols, j ∉ supp i → a i j = 0)
    (mass : ∀ i ∈ rows, ∑ j ∈ supp i, ∑ k ∈ rows, a k j ^ 2 ≤ H) :
    (∑ i ∈ rows, ∑ k ∈ rows, (∑ j ∈ cols, a i j * a k j)^2) ≤
      (∑ i ∈ rows, ∑ j ∈ cols, a i j ^ 2)*H := by
  rw [sum_mul]
  refine sum_le_sum fun i hi => ?_
  calc
    _ ≤ ∑ k ∈ rows, (∑ j ∈ cols, a i j ^ 2) * ∑ j ∈ supp i, a k j ^ 2 :=
      sum_le_sum fun k _ => support_cs cols (supp i) (a i) (a k) (sub i hi) (zero i hi)
    _ = (∑ j ∈ cols, a i j ^ 2) * ∑ j ∈ supp i, ∑ k ∈ rows, a k j ^ 2 := by
      rw [← mul_sum, sum_comm (s := rows) (t := supp i)]
    _ ≤ _ := mul_le_mul_of_nonneg_left (mass i hi) (sum_nonneg fun _ _ => sq_nonneg _)

/-- Bessel's inequality from the squared norm of the residual. -/
theorem bessel [DecidableEq L] (s : Finset I) (m : Finset L)
    (v : L → I → ℝ) (x : I → ℝ)
    (orth : ∀ a ∈ m, ∀ b ∈ m, ∑ i ∈ s, v a i*v b i = if a = b then 1 else 0) :
    (∑ a ∈ m, (∑ i ∈ s, x i*v a i)^2) ≤ ∑ i ∈ s, x i ^ 2 := by
  let c := fun a => ∑ i ∈ s, x i*v a i
  let y := fun i => ∑ a ∈ m, c a*v a i
  have dot (a : L) (ha : a ∈ m) : ∑ i ∈ s, v a i * y i = c a := by
    simp only [y, mul_sum]
    rw [sum_comm]
    have h (b : L) (hb : b ∈ m) :
        ∑ i ∈ s, v a i * (c b * v b i) = c b * (if a = b then 1 else 0) := by
      rw [← orth a ha b hb, mul_sum]
      exact sum_congr rfl fun i _ => by ring
    rw [sum_congr rfl h]
    simp [ha]
  have prod (z : I → ℝ) :
      ∑ i ∈ s, z i * y i = ∑ a ∈ m, c a * ∑ i ∈ s, z i * v a i := by
    simp only [y, mul_sum]
    rw [sum_comm]
    exact sum_congr rfl fun a _ => sum_congr rfl fun i _ => by ring
  have xy : ∑ i ∈ s, x i*y i = ∑ a ∈ m, c a^2 := by
    rw [prod x]
    exact sum_congr rfl fun a _ => (sq (c a)).symm
  have yy : ∑ i ∈ s, y i*y i = ∑ a ∈ m, c a^2 := by
    rw [prod y]
    refine sum_congr rfl fun a ha => ?_
    have hh : ∑ i ∈ s, y i * v a i = c a := by
      simp_rw [mul_comm (y _)]; exact dot a ha
    rw [hh, sq]
  have nn : 0 ≤ ∑ i ∈ s, (x i^2 - 2*(x i*y i) + y i*y i) :=
    sum_nonneg fun i _ => by nlinarith [sq_nonneg (x i-y i)]
  rw [sum_add_distrib, sum_sub_distrib, ← mul_sum, xy, yy] at nn
  change (∑ a ∈ m, c a ^ 2) ≤ _
  linarith

/-- One mode spends at most K units of squared mass on column supports.
Here D is the 0/1 incidence table of the support relation. -/
theorem load (rows : Finset I) (cols : Finset J) (D : I → J → ℝ)
    (v : I → ℝ) (K : ℝ)
    (norm : ∑ i ∈ rows, v i^2 = 1)
    (budget : ∀ i ∈ rows, ∑ j ∈ cols, D i j ≤ K) :
    (∑ j ∈ cols, ∑ i ∈ rows, D i j * v i^2) ≤ K := by
  rw [sum_comm]
  calc
    _ ≤ ∑ i ∈ rows, K * v i^2 := by
      refine sum_le_sum fun i hi => ?_
      rw [← sum_mul]
      exact mul_le_mul_of_nonneg_right (budget i hi) (sq_nonneg _)
    _ = K := by rw [← mul_sum, norm, mul_one]

theorem cap (mass energy usage t : ℝ)
    (ht : 0 ≤ t) (hu : 0 ≤ usage)
    (full : energy ≤ mass) (sparse : energy ≤ mass*usage) :
    energy ≤ max (mass-t) 0 + t*usage := by
  rcases le_total usage 1 with lo|hi
  · rcases le_total mass t with small|large
    · have h := mul_le_mul_of_nonneg_right small hu
      linarith [le_max_right (mass-t) 0]
    · have h := mul_nonneg (sub_nonneg.mpr large) (sub_nonneg.mpr lo)
      linarith [le_max_left (mass-t) 0]
  · linarith [mul_le_mul_of_nonneg_left hi ht, le_max_left (mass-t) 0]

theorem cap_sum (s : Finset J) (mass energy usage : J → ℝ) (t B : ℝ)
    (ht : 0 ≤ t) (hu : ∀ j ∈ s, 0 ≤ usage j)
    (full : ∀ j ∈ s, energy j ≤ mass j)
    (sparse : ∀ j ∈ s, energy j ≤ mass j * usage j)
    (budget : ∑ j ∈ s, usage j ≤ B) :
    (∑ j ∈ s, energy j) ≤ (∑ j ∈ s, max (mass j-t) 0) + t*B := by
  calc
    _ ≤ ∑ j ∈ s, (max (mass j-t) 0 + t * usage j) :=
      sum_le_sum fun j hj => cap _ _ _ _ ht (hu j hj) (full j hj) (sparse j hj)
    _ ≤ _ := by
      rw [sum_add_distrib, ← mul_sum]
      exact add_le_add_left (mul_le_mul_of_nonneg_left budget ht) _

theorem top_sum (s top : Finset J) (mass : J → ℝ) (t : ℝ)
    (sub : top ⊆ s) (inside : ∀ j ∈ top, t ≤ mass j)
    (outside : ∀ j ∈ s, j ∉ top → mass j ≤ t) :
    (∑ j ∈ s, max (mass j-t) 0) + t*(top.card : ℝ) = ∑ j ∈ top, mass j := by
  have h : ∑ j ∈ top, max (mass j-t) 0 = ∑ j ∈ s, max (mass j-t) 0 :=
    sum_subset sub fun j hj hn => max_eq_right (sub_nonpos.mpr (outside j hj hn))
  rw [← h]
  have e : ∑ j ∈ top, max (mass j-t) 0 = ∑ j ∈ top, (mass j-t) :=
    sum_congr rfl fun j hj => max_eq_left (sub_nonneg.mpr (inside j hj))
  rw [e, sum_sub_distrib, sum_const, nsmul_eq_mul]
  ring

/-- For any orthonormal r-frame, the sum of the column energies
captured by the frame is bounded by the largest rK column masses.
The caller supplies the boundary of the sorted prefix. Matrices with
fewer columns can be padded with zero columns. -/
theorem sparse_frame [DecidableEq I] [DecidableEq L]
    (rows : Finset I) (cols top : Finset J) (m : Finset L)
    (F : I → J → ℝ) (v : L → I → ℝ) (S : J → Finset I)
    (K : ℕ) (t : ℝ)
    (sub : ∀ j ∈ cols, S j ⊆ rows)
    (zero : ∀ j ∈ cols, ∀ i ∈ rows, i ∉ S j → F i j = 0)
    (width : ∀ i ∈ rows, (cols.filter (fun j => i ∈ S j)).card ≤ K)
    (orth : ∀ a ∈ m, ∀ b ∈ m,
        ∑ i ∈ rows, v a i*v b i = if a = b then 1 else 0)
    (size : top.card = m.card*K) (prefixSub : top ⊆ cols)
    (ht : 0 ≤ t)
    (inside : ∀ j ∈ top, t ≤ ∑ i ∈ rows, F i j ^ 2)
    (outside : ∀ j ∈ cols, j ∉ top → ∑ i ∈ rows, F i j ^ 2 ≤ t) :
    (∑ j ∈ cols, ∑ a ∈ m, (∑ i ∈ rows, F i j * v a i)^2) ≤
      ∑ j ∈ top, ∑ i ∈ rows, F i j ^ 2 := by
  let w := fun j => ∑ i ∈ rows, F i j ^ 2
  let y := fun j => ∑ a ∈ m, (∑ i ∈ rows, F i j * v a i)^2
  let z := fun j => ∑ a ∈ m, ∑ i ∈ S j, v a i ^ 2
  have full : ∀ j ∈ cols, y j ≤ w j :=
    fun j _ => bessel rows m v (fun i => F i j) orth
  have sparse : ∀ j ∈ cols, y j ≤ w j * z j := by
    intro j hj
    unfold y z
    rw [mul_sum]
    exact sum_le_sum fun a _ => support_cs rows (S j) (fun i => F i j)
      (v a) (sub j hj) (zero j hj)
  have nonneg : ∀ j ∈ cols, 0 ≤ z j := fun j _ =>
    sum_nonneg fun a _ => sum_nonneg fun i _ => sq_nonneg _
  let D := fun i j => if i ∈ S j then (1 : ℝ) else 0
  have budget : ∀ i ∈ rows, ∑ j ∈ cols, D i j ≤ (K : ℝ) := by
    intro i hi
    have e : ∑ j ∈ cols, D i j = ((cols.filter fun j => i ∈ S j).card : ℝ) := by
      unfold D
      rw [← sum_filter]
      simp
    rw [e]
    exact Nat.cast_le.mpr (width i hi)
  have via (j : J) (hj : j ∈ cols) (a : L) :
      (∑ i ∈ S j, v a i ^ 2) = ∑ i ∈ rows, D i j * v a i ^ 2 := by
    have h : (∑ i ∈ S j, D i j * v a i ^ 2) =
          ∑ i ∈ rows, D i j * v a i ^ 2 :=
      sum_subset (sub j hj) fun i _ hn => by simp [D, hn]
    rw [← h]
    exact sum_congr rfl fun i hi => by simp [D, hi]
  have total : ∑ j ∈ cols, z j ≤ (top.card : ℝ) := by
    unfold z
    rw [sum_comm]
    calc
      _ ≤ ∑ _a ∈ m, (K : ℝ) := by
        refine sum_le_sum fun a ha => ?_
        have norm : ∑ i ∈ rows, v a i ^ 2 = 1 := by
          simpa only [sq, if_pos rfl] using orth a ha a ha
        rw [sum_congr rfl (fun j hj => via j hj a)]
        exact load rows cols D (v a) _ norm budget
      _ = _ := by rw [sum_const, nsmul_eq_mul, size, Nat.cast_mul]
  have h := cap_sum cols w y z t _ ht nonneg full sparse total
  exact h.trans_eq (top_sum cols top w t prefixSub inside outside)

end Frames

#print axioms Frames.support_cs
#print axioms Frames.purity
#print axioms Frames.bessel
#print axioms Frames.load
#print axioms Frames.cap
#print axioms Frames.cap_sum
#print axioms Frames.top_sum
#print axioms Frames.sparse_frame
