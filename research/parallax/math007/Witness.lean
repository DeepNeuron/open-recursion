import Init

namespace Witness

-- Vertex x is negative exactly when bit x of 447 is set.
def signAt (x : Nat) : Int := if (447 : Nat).testBit x then -1 else 1
def factor (s x i : Nat) : Int :=
  if s.testBit i && x.testBit i then -1 else 1
def coefficient (s : Nat) : Int :=
  ((List.range 16).map fun x => signAt x * factor s x 0 * factor s x 1 *
    factor s x 2 * factor s x 3).sum

set_option maxRecDepth 8000
set_option maxHeartbeats 5000000

theorem spectrum : (List.range 16).map coefficient =
    [0, 0, -4, -4, -4, -4, 0, 0, -12, 4, 0, 0, 0, 0, 4, 4] := by
  decide +kernel

-- Common multiple of all possible denominators. Budget 16, 12 tokens.
def den : Nat := ((List.range 13).map fun j => 3 + 4*j).foldl (· * ·) 1
def phi (j : Nat) : Nat := den / (3 + 4*j) * (4*j)
-- Insert the seven unit weights and one ninefold weight from spectrum.
-- Score in units 1/(16*den), with tokens ordered by increasing bit.
def value (a b c d : Nat) : Nat :=
  phi b + phi (a+b) + phi c + phi (a+c) + 9 * phi d + phi (a+d) +
    phi (b+c+d) + phi (a+b+c+d)

-- The first coordinate is empty. Each of the other three can donate
-- to exactly three destinations. Two simultaneous transfers escape.
theorem strictTrap :
    let v := value 0 3 3 6
    value 1 2 3 6 < v ∧ value 0 2 4 6 < v ∧ value 0 2 3 7 < v ∧
    value 1 3 2 6 < v ∧ value 0 4 2 6 < v ∧ value 0 3 2 7 < v ∧
    value 1 3 3 5 < v ∧ value 0 4 3 5 < v ∧ value 0 3 4 5 < v ∧
    v < value 1 2 2 7 ∧
    v * 765 = 668 * (16 * den) ∧
    value 1 2 2 7 * 9536065 = 8329282 * (16 * den) := by
  decide +kernel

end Witness
#print axioms Witness.spectrum
#print axioms Witness.strictTrap
