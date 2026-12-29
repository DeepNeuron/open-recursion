import Pool
open RescuePool Bridge

def finishes (n h c r b k e w : Nat) : Bool :=
  let s := run n c (b-r) k w h
  s.1 == n && decide (r*s.2 + k*n + e < b*s.2)

def fastest (n h c r b k e w : Nat) : Bool :=
  let x := early n c
  let a := units x h
  x h == n && decide (r*a + k*n + e < b*a) &&
    (List.range (h+1)).all fun t =>
      decide (r * units x t + k * x t ≤ w + b * units x t)

def minimumSeed (upper : Nat) (works : Nat → Bool) : String :=
  match (List.range (upper+1)).find? works with
  | none => "-1"
  | some w => toString w

def main : IO Unit := do
  for n in [1:6] do
    for h in [:7] do
      for c in [:4] do
        for r in [:3] do
          for b in [:6] do
            for k in [:4] do
              for e in [:2] do
                let any := minimumSeed (k*n) (finishes n h c r b k e)
                let fast := minimumSeed (k*n) (fastest n h c r b k e)
                IO.println s!"{n},{h},{c},{r},{b},{k},{e},{any},{fast}"
