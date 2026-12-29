import Init

namespace FourSigns
def vertices := List.range 16
def bits := [1, 2, 4, 8]
def char (s x : Nat) : Int :=
  if (bits.filter fun b => (s &&& x &&& b) != 0).length % 2 == 0 then 1 else -1
def size (s : Nat) : Int := (bits.filter fun b => s &&& b != 0).length
def f (x : Nat) : Int := if (x &&& 4) == 0 then char 8 x else char 3 x
def mass (x : Nat) : Int :=
  4 - ((bits.filter fun b => f x != f (x ^^^ b)).length : Int)
def coeff (s : Nat) := (vertices.map fun x => f x * char s x).sum
def beta (s : Nat) := (vertices.map fun x => mass x * f x * char s x).sum

set_option maxRecDepth 8000
set_option maxHeartbeats 5000000

-- Counts use all 16 vertices, so a flip count of 8 means influence 1/2.
theorem edges :
    (vertices.all fun x => (f x)^2 == 1) = true ∧ coeff 0 = 0 ∧
    (bits.map fun b => (vertices.filter fun x => f x != f (x ^^^ b)).length)
      = [8, 8, 8, 8] := by
  decide +kernel

-- The contact law has denominator 32 and uniform coordinate prices.
theorem moments :
    (vertices.map mass).sum = 32 ∧
    (vertices.all fun x => decide (0 < mass x)) = true ∧
    (vertices.all fun s => beta s == (4 - size s)*coeff s) = true := by
  decide +kernel

-- Masks containing the last bit. Divide by 32 before squaring.
theorem obstruction :
    ((vertices.filter fun s => s &&& 8 != 0).map beta) = [24,0,0,0,16,0,0,0] ∧
    (8 : Int) * (2 * beta 8 ^ 2 + beta 12 ^ 2) = 11 * 32^2 := by
  decide +kernel
end FourSigns
#print axioms FourSigns.edges
#print axioms FourSigns.moments
#print axioms FourSigns.obstruction

namespace FiveSigns
def cube := List.range 32
def short (x : Nat) := (x &&& 4) == 0 && (x &&& 24) != 0
def sign (x b : Nat) : Int := if (x &&& b) == 0 then 1 else -1
def mux (x : Nat) : Int := sign x (if short x then 2 else 1)
def weight (x : Nat) : Int := if short x then 5 else 1
def signed (h : Nat → Int) := (cube.map fun x => weight x * mux x * h x).sum

set_option maxRecDepth 8000
set_option maxHeartbeats 5000000

-- Only the first coordinate attains M = 20/32. Every permitted price
-- vector must give it mass one.
theorem unique :
    (cube.map mux).sum = 0 ∧ (cube.all fun x => (mux x)^2 == 1) = true ∧
    ([1,2,4,8,16].map fun b =>
      (cube.filter fun x => mux x != mux (x ^^^ b)).length) = [20,12,12,4,4] := by
  decide +kernel

-- Probabilities use denominator 80. The density equation holds pointwise.
-- The singleton and pair alone give normalized energy 27/20.
theorem forced :
    (cube.map weight).sum = 80 ∧
    (cube.all fun x => decide (0 < weight x ∧
      2*weight x*mux x = 10*mux x - 4*(mux x-mux (x ^^^ 1)))) = true ∧
    signed (fun x => sign x 2) = 60 ∧
    signed (fun x => sign x 2 * sign x 4) = 60 ∧
    (20 : Int)*32*(2*60^2+60^2) = 27*20*2*80^2 := by
  decide +kernel
end FiveSigns
#print axioms FiveSigns.unique
#print axioms FiveSigns.forced
