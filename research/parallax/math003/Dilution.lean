import Conservation

namespace Concentration
open Finset

/-- Two Cauchy–Schwarz steps quantify the effect of an interaction
supported on a small event. p is the weight of each point, not of the event. -/
theorem spike {X : Type} (s : Finset X) (p r h : X → ℝ) (hp : ∀ x, 0 ≤ p x) :
    (∑ x ∈ s, p x * (r x * h x)) ^ 4 ≤
    (∑ x ∈ s, p x * r x ^ 2)^2 * (∑ x ∈ s, p x) * ∑ x ∈ s, p x * h x ^ 4 := by
  have cs : (∑ x ∈ s, p x * (r x * h x)) ^ 2 ≤
      (∑ x ∈ s, p x * r x ^ 2) * ∑ x ∈ s, p x * h x ^ 2 := by
    apply sum_sq_le_sum_mul_sum_of_sq_eq_mul
    · exact fun x _ => mul_nonneg (hp x) (sq_nonneg _)
    · exact fun x _ => mul_nonneg (hp x) (sq_nonneg _)
    · intro x _
      ring
  have cs' : (∑ x ∈ s, p x * h x ^ 2) ^ 2 ≤
      (∑ x ∈ s, p x) * ∑ x ∈ s, p x * h x ^ 4 := by
    apply sum_sq_le_sum_mul_sum_of_sq_eq_mul
    · exact fun x _ => hp x
    · exact fun x _ => mul_nonneg (hp x) (by rw [show 4 = 2*2 from rfl, pow_mul]; exact sq_nonneg _)
    · intro x _
      ring
  have hh := pow_le_pow_left₀ (sq_nonneg _) cs 2
  rw [← pow_mul, mul_pow] at hh
  rw [mul_assoc _ (∑ x ∈ s, p x)]
  exact hh.trans (mul_le_mul_of_nonneg_left cs' (sq_nonneg _))

/-- The mixed Fourier term vanishes when the two spectra are disjoint. -/
theorem disjoint {X : Type} (s : Finset X) (a b w : X → ℝ) (e : ℝ)
    (sep : ∀ x ∈ s, a x * b x = 0) :
    ∑ x ∈ s, w x * (a x + e*b x)^2 =
    (∑ x ∈ s, w x * a x ^ 2) + e^2 * ∑ x ∈ s, w x * b x ^ 2 := by
  rw [mul_sum, ← sum_add_distrib]
  refine sum_congr rfl fun x hx => ?_
  calc
    _ = w x * a x ^ 2 + e^2 * (w x * b x ^ 2) + 2*w x*e*(a x*b x) := by ring
    _ = _ := by rw [sep x hx, mul_zero, add_zero]

/-- A finite obstruction to a uniform improvement on a subclass.
The existence of approximants is explicitly a hypothesis. -/
theorem transfer {A : Type} (R : A → ℝ) (hard : A → Prop)
    (approx : ∀ f ε, 0 < ε → ∃ g, hard g ∧ R g ≤ R f + ε)
    (c : ℝ) : (∀ g, hard g → c ≤ R g) ↔ (∀ f, c ≤ R f) := by
  constructor
  · intro h f
    by_contra bad
    obtain ⟨g,hg,hclose⟩ := approx f ((c-R f)/2) (by linarith)
    linarith [h g hg]
  · exact fun h g _ => h g

end Concentration
#print axioms Concentration.spike
#print axioms Concentration.disjoint
#print axioms Concentration.transfer
