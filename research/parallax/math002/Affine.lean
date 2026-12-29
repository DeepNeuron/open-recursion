import Moments

namespace Coherence
open Finset

/-- Exact degree-one case, including a bias. The only data are bounded
values at the sign vertices and an upper bound on singleton squares. -/
theorem affine {I : Type} [Fintype I] (a : I → ℝ) (c M : ℝ) (hm : 0 ≤ M)
    (cap : ∀ i, (a i)^2 ≤ M)
    (bounded : ∀ x : I → ℝ, (∀ i, x i = 1 ∨ x i = -1) →
      |c + ∑ i, a i * x i| ≤ 1) :
    (∑ i, (a i)^2)^2 ≤ M := by
  let x := fun i => if 0 ≤ a i then (1 : ℝ) else -1
  have hx : ∀ i, x i = 1 ∨ x i = -1 := by
    intro i
    unfold x
    split
    · exact Or.inl rfl
    · exact Or.inr rfl
  have hn : ∀ i, -x i = 1 ∨ -x i = -1 := by
    intro i
    rcases hx i with h | h <;> simp [h]
  have h := (abs_le.mp (bounded x hx)).2
  have g := (abs_le.mp (bounded (fun i => -x i) hn)).1
  simp only [mul_neg, sum_neg_distrib] at g
  have budget : ∑ i, |a i| ≤ 1 := by
    have e (i : I) : |a i| = a i * x i := by
      unfold x
      split
      · next hi => simp [abs_of_nonneg hi]
      · next hi => simp [abs_of_neg (lt_of_not_ge hi)]
    simp_rw [e]
    linarith
  have bound := aggregate univ (fun i => (a i)^2) (fun i => |a i|) (fun i => abs_nonneg _)
    hm (fun i _ => by
      rw [sq_abs, sq ((a i)^2)]
      exact mul_le_mul_of_nonneg_right (cap i) (sq_nonneg _))
  refine bound.trans (mul_le_of_le_one_right hm ?_)
  simpa using pow_le_pow_left₀ (sum_nonneg fun i _ => abs_nonneg (a i)) budget 2

end Coherence
#print axioms Coherence.affine
