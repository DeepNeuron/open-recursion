import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

namespace FloorBridge

def ev (a b c w : ℝ) := a + b*w + c*w^2

/-- Rows for the flag-constant, flag-linear and flag-quadratic parts.
    In a polynomial identity use this at each fixed z. -/
theorem cancellations (a b c : ℝ) :
    (7/2)*(ev a b c (1/3) - ev a b c (3/7)) = -b/3 - 16*c/63 ∧
    9*ev a b c (1/3) - 21*ev a b c (3/7) + 12*ev a b c (1/2) = c/7 := by
  unfold ev
  constructor <;> ring

theorem reconstruct (a b c : ℝ) :
    ev a b c 0 = ev a b c (1/3) +
      (7/2)*(ev a b c (1/3) - ev a b c (3/7)) +
      (9*ev a b c (1/3) - 21*ev a b c (3/7) + 12*ev a b c (1/2)) := by
  unfold ev
  ring

/-- For the normalized order-eleven coefficient x, the five-node
    identity reads slope = observation + residual*x. -/
theorem required (slope observation residual x maxObs : ℝ)
    (identity : slope = observation + residual*x)
    (ho : observation ≤ maxObs)
    (margin : maxObs + |residual|/2 < slope) : 1/2 < |x| := by
  by_contra! h
  have hprod := mul_le_mul_of_nonneg_left h (abs_nonneg residual)
  rw [← abs_mul] at hprod
  linarith only [identity, ho, margin, hprod, le_abs_self (residual*x)]

/-- Sum the three extrapolated bounds at z = 1. -/
theorem combine (r s t a b c : ℝ)
    (h0 : |r| ≤ 2^11*a)
    (h1 : |s| ≤ (7/2)*(5/2)^7*(a+b))
    (h2 : |t| ≤ 3^3*(9*a+21*b+12*c)) :
    |r+s+t| ≤ 2^11*a + (7/2)*(5/2)^7*(a+b) + 3^3*(9*a+21*b+12*c) := by
  exact (abs_add_le _ _).trans
    (add_le_add ((abs_add_le _ _).trans (add_le_add h0 h1)) h2)

end FloorBridge
#print axioms FloorBridge.cancellations
#print axioms FloorBridge.reconstruct
#print axioms FloorBridge.required
#print axioms FloorBridge.combine
