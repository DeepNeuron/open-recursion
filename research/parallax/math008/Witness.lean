import Init

namespace BlockWitness

-- Values stored in units of 1/2. Every mask uses one bit per coordinate.
def cube := List.range 16
def x (z i : Nat) : Int := if z.testBit i then -1 else 1
def f (z : Nat) : Int := x z 0 * x z 1 + x z 2 * x z 3
def h (z : Nat) : Int := x z 0 * x z 3 - x z 1 * x z 2
def g (z : Nat) : Int := f z + h z
def sqSum (a : Nat → Int) : Int := (cube.map fun z => (a z)^2).sum
def edges (a : Nat → Int) : List Int :=
  ([1, 2, 4, 8] : List Nat).map fun b => sqSum fun z => a z - a (z ^^^ b)

set_option maxRecDepth 8000
set_option maxHeartbeats 6000000

theorem contacts :
    (cube.filter fun z => f z != 0).length = 8 ∧
    (cube.all fun z => decide ((f z)^2 ≤ 4 ∧ (g z)^2 ≤ 4 ∧ f z * h z = 0)) = true := by
  decide +kernel

-- Squared sums divide by 64. The edge numerators divide by 256.
theorem improvement :
    (cube.map f).sum = 0 ∧ (cube.map g).sum = 0 ∧
    sqSum f = 32 ∧ sqSum g = 64 ∧
    edges f = [64, 64, 64, 64] ∧ edges g = [128, 128, 128, 128] ∧
    2 * 128 * 32^2 = 64 * 64^2 := by
  decide +kernel

end BlockWitness
#print axioms BlockWitness.contacts
#print axioms BlockWitness.improvement
