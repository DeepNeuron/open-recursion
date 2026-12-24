import Std

/-! Small proposed certificates, deliberately not a proof of agency,
thermodynamic closure, or the Python implementation. -/

namespace Boundary

def nextEnergy (e intake sink : Nat) : Nat := e + intake - sink

theorem balance (e intake sink : Nat) (h : sink ≤ e + intake) :
    nextEnergy e intake sink + sink = e + intake := by
  unfold nextEnergy
  omega

-- Every three inputs mapped into two physical symbols have a collision.
theorem binary_collision (a b c : Bool) :
    a = b ∨ a = c ∨ b = c := by
  cases a <;> cases b <;> cases c <;> decide

-- No deterministic encoder/decoder with just one binary physical symbol
-- can exactly reconstruct three distinguishable target values.
theorem no_perfect_three (enc : Nat → Bool) (dec : Bool → Nat)
    (h0 : dec (enc 0) = 0) (h1 : dec (enc 1) = 1)
    (h2 : dec (enc 2) = 2) : False := by
  rcases binary_collision (enc 0) (enc 1) (enc 2) with h | h | h
  · have hd := congrArg dec h
    omega
  · have hd := congrArg dec h
    omega
  · have hd := congrArg dec h
    omega

-- Count at most one exact reconstruction per code, given the injectivity
-- of successful targets into deterministic decoder symbols. This is a
-- counting sublemma, not a formalization of arbitrary physical computing.
def successfulCodes : List Bool → Nat
  | [] => 0
  | b :: bs => (if b then 1 else 0) + successfulCodes bs

theorem successfulCodes_le (bs : List Bool) :
    successfulCodes bs ≤ bs.length := by
  induction bs with
  | nil => simp [successfulCodes]
  | cons b bs ih =>
    cases b <;> simp [successfulCodes] <;> omega

end Boundary
