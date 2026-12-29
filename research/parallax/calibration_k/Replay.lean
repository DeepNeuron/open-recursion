import Calibration
import Sampling

open Calibration FixedDraw

def flags : Nat → Nat → List Bool
  | 0, _ => []
  | n+1, code =>
    let rest := flags n (code / 3)
    match code % 3 with
    | 0 => rest
    | 1 => false :: rest
    | _ => true :: rest

def mask (n m d c : Nat) : Nat :=
  ((List.range (n+1)).filter (fun k =>
    decide (d - c ≤ k ∧ k ≤ n - m + min m (d+c)))).foldl (fun a i => a + 2^i) 0

/-- Enumerate every subset once, in decreasing order within each subset. -/
def subsets : Nat → Nat → List (List Nat)
  | 0, m => if m = 0 then [[]] else []
  | _+1, 0 => [[]]
  | n+1, m+1 => subsets n (m+1) ++ (subsets n m).map (n :: ·)

def score (k : Nat) (draw : List Nat) := draw.countP fun i => decide (i < k)

def main (args : List String) : IO Unit := do
  if args == ["records"] then
    for n in [:9] do
      for code in [:3^n] do
        let xs := flags n code
        let m := xs.length
        let d := hits xs
        for c in [:m+1] do
          IO.println s!"{n} {code} {c} {m} {d} {mask n m d c}"
  else if args == ["sampling"] then
    for n in [1:11] do
      for m in [:n+1] do
        let draws := subsets n m
        for k in [:n+1] do
          for x in [:m+1] do
            IO.println s!"tail {n} {m} {k} {x} {tail draws (score k) x}"
        for q in [20,4] do
          for c in [:m+1] do
            let limits := (List.range (m+1)).map fun d =>
              upper draws score n 1 q (min m (d+c))
            for d in [:m+1] do
              IO.println s!"upper {n} {m} {q} {c} {d} {limits[d]!}"
            for k in [:n+1] do
              let misses := draws.countP fun s => decide (limits[score k s - c]! < k)
              IO.println s!"risk {n} {m} {q} {c} {k} {misses} {draws.length}"
  else throw (IO.userError "expected records or sampling")
