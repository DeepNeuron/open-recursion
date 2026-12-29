import Std

/- Order-theoretic replay via upward closures and maximal negative cases.
   Generate rules as fixed points of closure and pair the two interventions. -/
namespace Census

def cube := List.range 8
def below (x y : Nat) : Bool := x &&& y == x

def mask (p : Nat → Bool) :=
  cube.foldl (fun n i => if p i then n + 2^i else n) 0

def upwards (t : Nat) := mask fun y => cube.any fun x => t.testBit x && below x y
def downwards (t : Nat) := mask fun x => cube.any fun y => t.testBit y && below x y
def rules := (List.range 256).filter fun n => upwards n == n

def minYes (f : Nat) := mask fun x =>
  f.testBit x && !(cube.any fun y => y != x && below y x && f.testBit y)

def maxNo (f : Nat) := mask fun x =>
  !f.testBit x && !(cube.any fun y => x != y && below x y && !f.testBit y)

def needed (f : Nat) :=
  let p := minYes f
  let n := maxNo f
  p + n + 256 * p + 65536 * n

def completions (n : Nat) :=
  let digit := fun i => n / (3^i) % 3
  let lo := upwards (mask fun i => digit i == 2)
  let hi := 255 - downwards (mask fun i => digit i == 1)
  rules.foldl (fun acc f =>
    if below lo f && below f hi then acc + 2^f else acc) 0

end Census
open Census

def main : IO Unit := do
  for f in rules do
    let required := needed f
    for j in rules do
      for l in rules do
        for u in rules do
          if below l u then
            let world := j + 256*l + 65536*u
            let diff := (j ^^^ f) + 256*(l ^^^ f) + 65536*(u ^^^ f)
            let mismatch := ((diff &&& required) != 0).toNat
            IO.println s!"{f} {world} {diff} {required} {mismatch}"
  for i in [0:6561] do
    IO.println s!"{i} {completions i}"
