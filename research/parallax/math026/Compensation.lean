import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace Compensation

def q (a b c t : ℝ) := (a*t+b)*t+c

/-- Endpoint and stationary point test. Only a concave quadratic
    with a stationary point strictly inside needs the last bound. -/
theorem upper (a b c l r t d : ℝ) (hl : l ≤ t) (hr : t ≤ r)
    (left : q a b c l ≤ d) (right : q a b c r ≤ d)
    (vertex : a < 0 → 0 < 2*a*l+b → 2*a*r+b < 0 → 4*a*d ≤ 4*a*c-b^2) :
    q a b c t ≤ d := by
  unfold q at *
  have L : a*(t+l)+b ≤ 0 → (a*t+b)*t+c ≤ d := by
    intro h
    nlinarith only [left, mul_nonpos_of_nonneg_of_nonpos (sub_nonneg.mpr hl) h]
  have R : 0 ≤ a*(r+t)+b → (a*t+b)*t+c ≤ d := by
    intro h
    nlinarith only [right, mul_nonneg (sub_nonneg.mpr hr) h]
  rcases le_or_gt 0 a with h|h
  · rcases le_total (2*a*t+b) 0 with ht|ht
    · apply L
      nlinarith only [ht, mul_le_mul_of_nonneg_left hl h]
    · apply R
      nlinarith only [ht, mul_le_mul_of_nonneg_left hr h]
  rcases le_or_gt (2*a*l+b) 0 with h₁|h₁
  · apply L
    nlinarith only [h₁, mul_le_mul_of_nonpos_left hl h.le]
  rcases le_or_gt 0 (2*a*r+b) with h₂|h₂
  · apply R
    nlinarith only [h₂, mul_le_mul_of_nonpos_left hr h.le]
  by_contra! bad
  have hneg := mul_neg_of_neg_of_pos h (sub_pos.mpr bad)
  nlinarith only [hneg, vertex h h₁ h₂, sq_nonneg (2*a*t+b)]

theorem box (a b c l r t d : ℝ) (hl : l ≤ t) (hr : t ≤ r)
    (left : |q a b c l| ≤ d) (right : |q a b c r| ≤ d)
    (vertex : (2*a*l+b)*(2*a*r+b) < 0 → |4*a*c-b^2| ≤ 4 * |a| * d) :
    |q a b c t| ≤ d := by
  rw [abs_le] at left right ⊢
  constructor
  · have neg (x : ℝ) : q (-a) (-b) (-c) x = -q a b c x := by unfold q; ring
    have H : q (-a) (-b) (-c) t ≤ d := by
      apply upper (-a) (-b) (-c) l r t d hl hr (by rw [neg]; linarith) (by rw [neg]; linarith)
      intro ha h₁ h₂
      have v := vertex (mul_neg_of_neg_of_pos (by linarith) (by linarith))
      rw [abs_le, abs_of_pos (show 0 < a by linarith)] at v
      linarith
    rw [neg] at H
    linarith
  · apply upper a b c l r t d hl hr left.2 right.2
    intro ha h₁ h₂
    have v := vertex (mul_neg_of_pos_of_neg h₁ h₂)
    rw [abs_le, abs_of_neg ha] at v
    linarith

/-- The strict sign test uses an interval shifted by the target sign. -/
theorem signed (x d : ℝ) (h : |2*x-d| ≤ d-1) : 0 < x ∧ x ≤ d := by
  rw [abs_le] at h
  constructor <;> linarith

/-- Orthogonal channel repair for uniform four-state blocks. -/
theorem repair (n a u v : ℝ) (hn : 0 < n) :
    u + (a-2*u/n)*(n/2) = n*a/2 ∧ v + (a-2*v/n)*(n/2) = n*a/2 := by
  have fix (x : ℝ) : x + (a-2*x/n)*(n/2) = n*a/2 := by
    have h := div_mul_cancel₀ (2*x) hn.ne'
    linarith
  exact ⟨fix u, fix v⟩

/-- Four-point Parseval in the disjoint channel basis. -/
theorem local_energy (a b c d : ℝ) :
    (a^2+b^2+c^2+d^2)/4 - ((a+b+c+d)/4)^2 =
    ((a+b-c-d)/4)^2 + (((a-b)/2)^2+((c-d)/2)^2)/2 := by ring

end Compensation
#print axioms Compensation.upper
#print axioms Compensation.box
#print axioms Compensation.signed
#print axioms Compensation.repair
#print axioms Compensation.local_energy
