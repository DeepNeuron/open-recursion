import Price
open Freedom Bridge

def digit (code i : Nat) := (code / 3^(2-i)) % 3

def feasible (loss label mask B e : Nat) : Bool :=
  let actions := List.range 3
  actions.any fun i =>
    mask.testBit i && actions.all fun j =>
      mask.testBit j ||
        (decide (digit loss i + e < digit loss j + B) &&
          (digit label i != digit label j || decide (digit loss i + e < digit loss j)))

def prices (n H c r k e : Nat) : String :=
  if n > c*H then "-1,-1,-1"
  else
    let d := cost H r k (late n H c) + e + 1
    let p := cost H r k (early n c) + e + 1
    let forced := (List.range (H+1)).all fun t => late n H c t == early n c t
    let f := if forced then toString p else "-1"
    s!"{d},{p},{f}"

def main : IO Unit := do
  for i in [:27] do
    for j in [:27] do
      for m in [:8] do
        for b in [:5] do
          for e in [:2] do
            IO.println s!"M,{i},{j},{m},{b},{e},{(feasible i j m b e).toNat}"
  for n in [1:6] do
    for h in [:6] do
      for c in [:4] do
        for r in [:4] do
          for k in [:4] do
            for e in [:3] do
              IO.println s!"B,{n},{h},{c},{r},{k},{e},{prices n h c r k e}"
