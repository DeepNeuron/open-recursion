import Rank

/-! Rank-one test quadratic form in coefficient space. -/
namespace Coherence
open Finset
variable {X S : Type} [Fintype X] [Fintype S]

theorem fullTest [DecidableEq S] (p : X → ℝ) (hp : ∀ x, 0 < p x)
    (χ : S → X → ℝ) (orth : ∀ s t, dot p (χ s) (χ t) = if s = t then 1 else 0)
    (complete : ∀ g : X → ℝ, ∃ b, synth χ b = g)
    (shift : S → S → S) (flip : ∀ s t, shift s (shift s t) = t)
    (law : ∀ s u x, χ s x * χ (shift s u) x = χ u x) (a : S → ℝ) :
    (∀ x, |synth χ a x| ≤ 1) ↔
    ∀ b : S → ℝ, ∑ u, corr shift a u * corr shift b u ≤ ∑ u, b u ^ 2 := by
  have bridge (b : S → ℝ) :
      (∑ u, corr shift a u * corr shift b u ≤ ∑ u, b u ^ 2) ↔
      (∑ x, p x * ((synth χ a x)^2 * (synth χ b x)^2)) ≤
        ∑ x, p x * (synth χ b x)^2 := by
    rw [← parseval p χ orth, ← second p χ orth]
    simp only [dot, moment, sq_abs, square χ shift flip law]
  constructor
  · intro h b
    apply (bridge b).mpr
    refine sum_le_sum fun x _ => mul_le_mul_of_nonneg_left ?_ (hp x).le
    have he := pow_le_pow_left₀ (abs_nonneg _) (h x) 2
    rw [sq_abs, one_pow] at he
    exact mul_le_of_le_one_left (sq_nonneg _) he
  · intro h x
    classical
    obtain ⟨b, hb⟩ := complete (fun y => if y = x then 1 else 0)
    have e := (bridge b).mp (h b)
    rw [hb] at e
    have v : p x * (synth χ a x)^2 ≤ p x * 1 := by
      simpa [ite_pow, mul_ite] using e
    apply le_of_sq_le_sq _ zero_le_one
    rw [sq_abs, one_pow]
    exact le_of_mul_le_mul_left v (hp x)

end Coherence
#print axioms Coherence.fullTest
