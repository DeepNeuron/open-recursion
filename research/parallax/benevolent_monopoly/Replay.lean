import Marginal
open Bridge

-- First target for which another conversion does not strictly save money.
def choose (n h c p s : Nat) : Option Nat :=
  (List.range (n+1)).find? fun q =>
    decide (q ≤ c*h ∧ n ≤ q+s ∧ (q = n ∨ q = c*h ∨ saved q c h ≤ p))

def main : IO Unit := do
  for n in [:7] do
    for h in [:6] do
      for c in [:4] do
        for p in [:6] do
          for s in [:n+1] do
            let key := s!"{n},{h},{c},{p},{s}"
            for q in [:n+1] do
              let cost := if q ≤ c*h ∧ n ≤ q+s then toString (minimum n h c p q) else "-"
              IO.println s!"T,{key},{q},{cost}"
            match choose n h c p s with
            | none => IO.println s!"G,{key},-,-"
            | some q => IO.println s!"G,{key},{minimum n h c p q},{q}"
