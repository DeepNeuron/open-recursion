import Std

-- Separate decoder for structured answers. Keys below are hand-derived.
def labels : Array String := #[
  "copy1","copy2","copy3","copy4","copy5","copy6","echo",
  "free0","p0","k0","free1","p1","k1","free2","p2","k2",
  "free3","p3","k3","free4","p4","k4","free5","p5","k5",
  "new","newGiven","reuse","reuseGiven"]

def width (i : Nat) :=
  if i == 6 || (i ≥ 7 && i < 25 && i%3 == 1) then 0 else 10

def decode (path : String) : IO (Array Nat) := do
  let rows ← IO.FS.lines path
  unless rows.size == 175 do throw (IO.userError "incomplete panel")
  let mut a := Array.replicate 174 99
  for row in rows.toList.drop 1 do
    let cols := (row.splitOn ",").toArray
    unless cols.size == 15 do throw (IO.userError "columns")
    let some seat := cols[0]!.toNat? | throw (IO.userError "seat")
    let k := labels.idxOf cols[1]!
    unless seat < 6 && k < 29 && cols[2]! == toString (width k) do
      throw (IO.userError "task")
    let index := seat*29+k
    if a[index]! != 99 then throw (IO.userError "duplicate")
    let mut score : Array Int := #[]
    for c in (cols.extract 4 14) do
      let some n := c.toInt? | throw (IO.userError "logit")
      score := score.push n
    let mut best := 0
    for j in [1:width k] do
      if score[j]! > score[best]! then best := j
    a := a.set! index best
  return a

def axes : Array (Nat × Nat) := #[(2,4),(3,6),(3,3),(2,3),(2,1),(3,2)]

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "one CSV required")
  let a ← decode path
  for seat in [:6] do
    let get := fun (i : Nat) => a[seat*29+i]!
    let mut copies := 0
    for i in [:6] do
      if get i == i+1 then copies := copies+1
    let mut powers := 0
    let mut factors := 0
    let mut exactHits := 0
    let mut transfers := 0
    for i in [:6] do
      let (p,k) := axes[i]!
      let u := get (8+3*i)
      let v := get (9+3*i)
      if u == p then powers := powers + 1
      if v == k then factors := factors + 1
      if u == p && v == k then exactHits := exactHits+1
      if (u == 2 || u == 3) && 1 ≤ v && v ≤ 6 then
        for b in [9:25] do
          if (b-2^p)*k*3^p == (b-2^u)*v*3^u then transfers := transfers+1
    IO.println s!"{seat} {copies} {get 25} {get 27} {get 26} {get 28} {powers} {factors} {exactHits} {transfers}"
