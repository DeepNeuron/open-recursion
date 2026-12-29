import Policy
import Standards

/- The replay uses componentwise comparisons and sizes of intersections.
   The Python oracle instead checks Boolean tests and all functions. -/
namespace Grid

def ids := [0,1,2]

def code (i a : Nat) := i / 5^(2-a) % 5

def le (x y : Nat) : Bool :=
  decide ((x-1) / 2 ≤ (y-1) / 2 ∧ (x-1) % 2 ≤ (y-1) % 2)

def bits (p : Nat → Bool) : Nat :=
  ids.foldl (fun m a => if p a then m + 2^a else m) 0

def masks (i : Nat) : Nat × Nat × Nat :=
  let live := fun a => code i a != 0
  let front := fun a => live a && ids.all fun b =>
    !live b || !le (code i b) (code i a) || le (code i a) (code i b)
  let best := fun a => live a && ids.all fun b =>
    !live b || le (code i a) (code i b)
  (bits live, bits front, bits best)

def common (r x y z a b c : Nat) :=
  (if x.testBit r then a else 7) &&&
  (if y.testBit r then b else 7) &&&
  (if z.testBit r then c else 7)

def size (m : Nat) := (m.testBit 0).toNat + (m.testBit 1).toNat + (m.testBit 2).toNat

def count (x y z a b c : Nat) :=
  ids.foldl (fun n r => n * size (common r x y z a b c)) 1
end Grid
open Grid

def main (args : List String) : IO Unit := do
  if args == ["menus"] then
    let table := ((List.range 125).map masks).toArray
    for i in [:125] do
      let (a,b,c) := table[i]!
      for j in [:125] do
        let (x,y,z) := table[j]!
        IO.println s!"{i} {j} {a &&& x} {b &&& y} {c &&& z}"
  else if args == ["channels"] then
    for x in [1:8] do
      for y in [1:8] do
        for z in [1:8] do
          for a in [:8] do
            for b in [:8] do
              for c in [:8] do
                IO.println s!"{x} {y} {z} {a} {b} {c} {count x y z a b c}"
  else throw (IO.userError "expected menus or channels")
