import ExitCover
open ExitCover

-- Label pairs in lexicographic order. Each selected bit is a separate
-- possible outage, never a simultaneous conjunction of seat failures.
def pairs (n : Nat) : List (Nat × Nat) :=
  (List.range n).flatMap fun a =>
    ((List.range n).filter (fun b => a < b)).map fun b => (a,b)

def hit (p : Portable) (edge : Nat × Nat) : Bool := p edge.1 || p edge.2

def main : IO Unit := do
  for n in [2:6] do
    let edges := (pairs n).zipIdx
    for graph in [:2^edges.length] do
      let active := (edges.filter fun e => graph.testBit e.2).map Prod.fst
      let mut fixed := n
      for mask in [:2^n] do
        let p : Portable := fun i => mask.testBit i
        let valid := active.all (hit p)
        if valid then fixed := min fixed (size p n)
        IO.println s!"S,{n},{graph},{mask},{valid.toNat}"
      let informed := if active.isEmpty then 0 else 1
      IO.println s!"M,{n},{graph},{fixed},{informed}"
