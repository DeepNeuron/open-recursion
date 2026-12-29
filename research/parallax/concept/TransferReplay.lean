import Std

/- Class membership is by ordered modular difference for cycles,
   by equal/unequal for permutations, and by ID for the identity. -/
def offset (i : Nat) := (i % 3 + 3 - i / 3) % 3
def allPoints := List.range 9

def check (n : Nat) (key : Nat → Nat) :=
  n.testBit 1 && !n.testBit 0 && allPoints.all fun i =>
    allPoints.all fun j => key i != key j || n.testBit i == n.testBit j

def errors (n : Nat) (truth : Nat → Bool) :=
  (allPoints.drop 2).countP fun i => n.testBit i != truth i

def main : IO Unit := do
  for i in [0:512] do
    let predictions := [check i id,check i offset,check i (fun j => min 1 (offset j))]
    let row := [i] ++ predictions.map Bool.toNat ++
      [errors i (fun j => offset j != 0),errors i (fun j => offset j == 1)]
    IO.println (String.intercalate " " (row.map toString))
