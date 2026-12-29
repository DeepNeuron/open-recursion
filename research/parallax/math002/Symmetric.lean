import Moments

/-!
Scalar part of the symmetric argument. Write A = d², P = n W₁,
Q = n W₂, R = n times the higher mass. The analytic estimates supplying
the hypotheses are proved on paper in PROOF.md.
-/
namespace Coherence
open Finset

theorem joint {A n P Q : ℝ}
    (hq : 0 ≤ Q) (hn : A ≤ 2*(n-1)) (ha : 0 < A)
    (bernstein : 2*(n-1)*Q + A*P ≤ A^2) :
    P+Q ≤ A := by
  apply le_of_mul_le_mul_left _ ha
  nlinarith only [bernstein, mul_le_mul_of_nonneg_right hn hq]

/-- Squared Taylor bound for the scalar recurrence of successive
derivatives. C bounds the previous square. -/
theorem derivativeStep {u v A k C : ℝ} (hk : k^2 ≤ A)
    (hu : u^2 ≤ A^2 * C) (hv : v^2 ≤ C) :
    (u + k^2*v)^2 ≤ 4*A^2*C := by
  have h : (k^2*v)^2 ≤ A^2*C := by
    rw [mul_pow]
    exact mul_le_mul (pow_le_pow_left₀ (sq_nonneg _) hk 2)
      hv (sq_nonneg _) (sq_nonneg _)
  nlinarith only [hu, h, sq_nonneg (u-k^2*v)]

theorem geometric (e : ℕ → ℝ) (m : ℕ)
    (nn : ∀ j, 0 ≤ e j) (decay : ∀ j, j+1 < m → 8*e (j+1) ≤ 3*e j) :
    5 * ∑ j ∈ range m, e j ≤ 8 * e 0 := by
  induction m generalizing e with
  | zero => simp only [range_zero, sum_empty, mul_zero]; linarith [nn 0]
  | succ m ih =>
    rw [sum_range_succ']
    by_cases h : m = 0
    · subst m
      simp
      linarith [nn 0]
    · have tail := ih (fun j => e (j+1)) (fun j => nn (j+1))
        (fun j hj => decay (j+1) (Nat.succ_lt_succ hj))
      have first := decay 0 (Nat.succ_lt_succ (Nat.pos_of_ne_zero h))
      linarith only [first,tail]

theorem smallTail (e : ℕ → ℝ) (m : ℕ) {A R : ℝ} (ha : 0 ≤ A)
    (bound : R ≤ ∑ j ∈ range m, e j)
    (start : 16*e 0 ≤ 9*A) (nn : ∀ j, 0 ≤ e j)
    (decay : ∀ j, j+1 < m → 8*e (j+1) ≤ 3*e j) : R ≤ A := by
  linarith [geometric e m nn decay]

/-- Unit constant. J = n times total influence and V is unscaled. -/
theorem symmetric {A n P Q R J V M : ℝ}
    (ha : 0 < A) (hn : 0 < n) (hv : 0 ≤ V) (bounded : V ≤ 1)
    (mass : n*V = P+Q+R) (hq : 0 ≤ Q) (hr : 0 ≤ R)
    (total : P+2*Q+3*R ≤ J) (maxInf : J ≤ n^2*M)
    (low : A < n → P+Q ≤ A) (tail : 2*A < n → R ≤ A) :
    V^2 ≤ A*M := by
  have u0 : 0 ≤ n*V := mul_nonneg hn.le hv
  have cost : n*V + 2*R ≤ J := by linarith
  have main : (n*V)^2 ≤ A*J := by
    by_cases h : n*V ≤ A
    · nlinarith only [mul_le_mul_of_nonneg_right h u0,
        mul_le_mul_of_nonneg_left (show n*V ≤ J by linarith) ha.le]
    · have big : A < n := by nlinarith
      have cap : n*V ≤ 2*A := by
        by_cases g : 2*A < n
        · linarith [low big,tail g]
        · nlinarith
      have one : n*V-A ≤ R := by linarith [low big]
      nlinarith only [mul_le_mul_of_nonneg_left one u0,
        mul_le_mul_of_nonneg_right cap hr, mul_le_mul_of_nonneg_left cost ha.le]
  apply le_of_mul_le_mul_left _ (pow_pos hn 2)
  nlinarith only [main, mul_le_mul_of_nonneg_left maxInf ha.le]

end Coherence
#print axioms Coherence.symmetric
#print axioms Coherence.smallTail
#print axioms Coherence.joint
#print axioms Coherence.derivativeStep

namespace Coherence
open Finset

/-- Assemble the two analytic inputs with elementary variance and influence identities.
The majorant e is n times the envelope for levels 3,4,...,d. -/
theorem unitBound {A n P Q R J V M : ℝ}
    (ha : 0 < A) (hn : 0 < n) (hv : 0 ≤ V) (bounded : V ≤ 1)
    (mass : n*V = P+Q+R) (hq : 0 ≤ Q) (hr : 0 ≤ R)
    (total : P+2*Q+3*R ≤ J) (maxInf : J ≤ n^2*M)
    (integerGap : A < n → A ≤ n-1)
    (bernstein : 2*(n-1)*Q + A*P ≤ A^2)
    (envelope : 2*A < n → ∃ (e : ℕ → ℝ) (m : ℕ), R ≤ ∑ j ∈ range m, e j ∧
      16*e 0 ≤ 9*A ∧ (∀ j, 0 ≤ e j) ∧ ∀ j, j+1 < m → 8*e (j+1) ≤ 3*e j) :
    V^2 ≤ A*M := by
  apply symmetric ha hn hv bounded mass hq hr total maxInf
  · intro h
    exact joint hq (by linarith [integerGap h] : A ≤ 2*(n-1)) ha bernstein
  · intro h
    obtain ⟨e,m,b,s,z,k⟩ := envelope h
    exact smallTail e m ha.le b s z k

end Coherence
#print axioms Coherence.unitBound
