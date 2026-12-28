import Std

namespace Scars

inductive Answer where
  | right
  | first
  | second
  deriving Repr, DecidableEq

open Answer

/-- Two probes assign opposite errors as the old one. -/
def hit (a b : Answer) : Int := if a = b then 1 else 0

def old (a b : Answer) := hit a first + hit b second
def foil (a b : Answer) := hit a second + hit b first
def net (a b : Answer) := old a b - foil a b

theorem split (a b : Answer) :
    old a b + foil a b + hit a right + hit b right = 2 := by
  cases a <;> cases b <;> decide

/-- Even a systematically wrong history-blind predictor cancels exactly. -/
theorem blind (x : Answer) : net x x = 0 := by
  cases x <;> decide

theorem maximum (a b : Answer) :
    net a b = 2 ↔ a = first ∧ b = second := by
  cases a <;> cases b <;> decide

/-- Failing the same number of tests does not fix which errors return. -/
example : old first second + foil first second = old second first + foil second first ∧
    net first second = 2 ∧ net second first = -2 := by decide

/-- Once full internal state coincides, a fixed subsequent test cannot recover
    a preferred historical error. No probabilistic assumptions are needed. -/
theorem reset {S T : Type} (challenge : S → T) (read : T → Answer)
    (x y : S) (same : x = y) :
    net (read (challenge x)) (read (challenge y)) = 0 := by
  rw [same]
  exact blind _

/-- The same argument fails if only the initial decisions agree. -/
example : ∃ (before after : Bool → Answer),
    before false = right ∧ before true = right ∧
    net (after false) (after true) = 2 := by
  exact ⟨fun _ => right, fun z => if z then second else first, by decide⟩

/-- Exact integer implementation of a five percentage point threshold. -/
theorem threshold (a b n : Int) : 20 * (a - b) ≥ n ↔ 100*a ≥ 100*b + 5*n := by
  omega

end Scars
