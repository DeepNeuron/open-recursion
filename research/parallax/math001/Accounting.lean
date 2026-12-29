-- Copyright 2026 David Turturean (adapted portions), Apache-2.0.
-- Modified for Open Recursion. See NOTICE-PSI and PROOF.md.
import Mathlib.Algebra.MvPolynomial.Degrees
import Mathlib.Data.ZMod.Basic
import Mathlib.GroupTheory.Perm.Basic
import Mathlib.Algebra.CharP.Lemmas
import Mathlib.Data.Fintype.Perm

/-!
PARALLAX-MATH-001. A profile counts marks separately in each direction.
Coefficients are parities of finite sets. No determinant lemma is used.
See README for the relation with Sra, Appendix A and PSI, Theorem 3.1.
-/
noncomputable section
namespace Butterfly
open Finset MvPolynomial Equiv Equiv.Perm
open scoped Pointwise
abbrev R (ι : Type) := MvPolynomial ι (ZMod 2)
variable {ι α : Type} [Fintype α] [DecidableEq α]

lemma twice (p : R ι) : p + p = 0 := by
  rw [← two_mul, show (2 : R ι) = 0 from by
    simpa only [map_ofNat, map_zero] using congrArg (C : ZMod 2 →+* R ι) (show (2 : ZMod 2) = 0 by decide), zero_mul]

/-- Sum over labeled permutations, each carrying all possible optional marks. -/
def tally (w : α → α → R ι) : R ι :=
  ∑ y : Perm α, ∏ x, w x (y x)

/-- A repeated intermediate row pairs off the destinations by a transposition. -/
lemma collision (w : α → α → R ι) (u : α → α) (hu : ¬ Function.Bijective u) :
    (∑ y : Perm α, ∏ x, w (u x) (y x)) = 0 := by
  classical
  rw [Finite.injective_iff_bijective.symm] at hu
  unfold Function.Injective at hu
  push Not at hu
  obtain ⟨i,j,hij,ne⟩ := hu
  refine sum_involution (fun y _ => y * Equiv.swap i j) ?_
    (fun y _ _ => (not_congr mul_swap_eq_iff).mpr ne) (fun _ _ => mem_univ _)
    (fun y _ => mul_swap_involutive i j y)
  intro y _
  have he : (∏ x, w (u x) (y x)) = ∏ x, w (u x) ((y * Equiv.swap i j) x) :=
    Fintype.prod_equiv (Equiv.swap i j) _ _ (by simp [apply_swap_eq_self hij])
  rw [he, twice]

/-- If intermediate rows are distinct, reindex the second marks by those rows. -/
lemma splitTally (p q : α → α → R ι) :
    tally (fun x y => ∑ z, p x z * q z y) = tally p * tally q := by
  classical
  unfold tally
  simp only [Fintype.prod_sum, prod_mul_distrib]
  rw [sum_comm]
  simp_rw [← Finset.mul_sum]
  rw [Finset.sum_mul]
  refine (sum_subset (filter_subset (Function.Bijective) (univ : Finset (α → α))) ?_).symm.trans ?_
  · intro u _ hu
    rw [collision q u (by simpa using hu), mul_zero]
  refine sum_bij (fun u h => Equiv.ofBijective u (mem_filter.mp h).2)
    (fun _ _ => mem_univ _) (fun _ _ _ _ h => by injection h)
    (fun b _ => ⟨b, mem_filter.mpr ⟨mem_univ _,b.bijective⟩, coe_fn_injective rfl⟩) ?_
  intro u hu
  let e := Equiv.ofBijective u (mem_filter.mp hu).2
  congr 1
  exact Fintype.sum_equiv (Equiv.mulRight e.symm) _ _ fun y =>
    Fintype.prod_equiv e _ _ (by intro x; change q (e x) (y x) = q (e x) (y (e.symm (e x))); simp)

variable [Fintype ι] [DecidableEq ι]

/-- Nonempty saved frames cost at least one mark. At a minimum odd
profile they cannot contribute. Adapted to F₂ from PSI DetLow/Unit. -/
lemma keep (u q : R ι) (hu : constantCoeff u = 1) (m : ι →₀ ℕ)
    (hm : ∀ m' ∈ q.support, ∑ i, m i ≤ ∑ i, m' i) :
    coeff m (u * q) = coeff m q := by
  rw [coeff_mul, Finset.sum_eq_single (0, m)]
  · have h0 : coeff 0 u = 1 := hu
    simp [h0]
  · rintro ⟨a,b⟩ hab hne
    have he : a + b = m := by simpa using hab
    have hb : coeff b q = 0 := by
      by_contra h
      have hle := hm b (mem_support_iff.mpr h)
      have hz : a = 0 := by
        ext i
        have ht : ∑ j, m j = ∑ j, a j + ∑ j, b j := by
          rw [← he]; simp [sum_add_distrib]
        have hi := single_le_sum (f := fun j => a j) (fun _ _ => Nat.zero_le _) (mem_univ i)
        simp only [Finsupp.zero_apply]
        omega
      exact hne (by simp [hz, ← he])
    simp [hb]
  · simp

omit [Fintype ι] in
/-- Each supported profile lies between the sum of required marks and
the sum of available slots, independently in every column. -/
lemma interval {β : Type} (s : Finset β) (f : β → R ι) (j : ι) (lo hi : β → ℕ)
    (h : ∀ x ∈ s, ∀ a ∈ (f x).support, lo x ≤ a j ∧ a j ≤ hi x)
    (a : ι →₀ ℕ) (ha : a ∈ (∏ x ∈ s, f x).support) :
    (∑ x ∈ s, lo x) ≤ a j ∧ a j ≤ ∑ x ∈ s, hi x := by
  classical
  induction s using Finset.induction_on generalizing a with
  | empty =>
    have hz : a = 0 := by simpa using ha
    simp [hz]
  | @insert b s hb ih =>
    rw [prod_insert hb] at ha
    obtain ⟨u,hu,v,hv,rfl⟩ := Finset.mem_add.mp (support_mul _ _ ha)
    obtain ⟨h1,h2⟩ := h b (by simp) u hu
    obtain ⟨h3,h4⟩ := ih (fun x hx => h x (mem_insert_of_mem hx)) v hv
    rw [sum_insert hb, sum_insert hb, Finsupp.add_apply]
    exact ⟨Nat.add_le_add h1 h3, Nat.add_le_add h2 h4⟩
end Butterfly
end
