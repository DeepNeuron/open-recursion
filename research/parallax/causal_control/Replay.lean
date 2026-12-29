import Control
open Control

def word (n code : Nat) : List Bool :=
  (List.range n).reverse.map fun i => code.testBit i

-- Use the classification, without traversing edges of the cube.
def matchesParity (n code : Nat) : Bool :=
  let b := code.testBit 0
  (List.range (2^n)).all fun i => code.testBit i == result b (word n i)

def main : IO Unit := do
  for n in [:5] do
    for code in [:2^(2^n)] do
      IO.println s!"T,{n},{code},{(matchesParity n code).toNat}"
  for n in [1:7] do
    for a in [false, true] do
      for b in [false, true] do
        for i in [:2^n] do
          for j in [:2^n] do
            let plan := fun s : Bool => word n (if s then j else i)
            let u := result false (plan a)
            let v := result true (plan b)
            let kind := if u == v then toString u.toNat else "-"
            IO.println s!"P,{n},{a.toNat},{b.toNat},{i},{j},{u.toNat},{v.toNat},{kind}"
