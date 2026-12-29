import Std

/- Decode the coded CSV without Python scores. Each trace and feature is
   packed into four bits, least significant bit first. -/
abbrev Table := Std.TreeMap (String × Nat × Nat × Nat) Nat
def stages := ["direct","repeat","carry","reset"]

def readData (text : String) : IO Table := do
  let mut rows : Table := {}
  let mut seen : Std.TreeSet (String × Nat × Nat × Nat × Nat) := {}
  for line in (text.trim.splitOn "\n").drop 1 do
    let [s,j,a,h,b,k,y,_,_,_] := line.splitOn "," | throw (IO.userError "width")
    let key := (a,s.toNat!,j.toNat!,h.toNat!)
    let i := b.toNat!*2+k.toNat!
    if seen.contains (a,s.toNat!,j.toNat!,h.toNat!,i) || y.toNat!>1 ||
       b.toNat!>1 || k.toNat!>1 || j.toNat!≥12 || s.toNat!≥6 || h.toNat!≥4 ||
       !stages.contains a then throw (IO.userError "bad case")
    seen := seen.insert (a,s.toNat!,j.toNat!,h.toNat!,i)
    rows := rows.insert key (rows.getD key 0 + y.toNat!*2^i)
  if seen.size != 4608 || rows.size != 1152 then throw (IO.userError "size")
  return rows

def bit (x i : Nat) := (x.testBit i).toNat

def edges (x : Nat) : Nat :=
  let a := bit x 0
  let b := bit x 1
  let c := bit x 2
  let d := bit x 3
  (a+b)%2 + 2*((c+d)%2) + 4*((a+c)%2) + 8*((b+d)%2)

def weight (x : Nat) := bit x 0 + bit x 1 + bit x 2 + bit x 3

def prototypes (rows : Table) (stage : String) (src seat fold : Nat) : Array (Array Nat) := Id.run do
  let mut totals := #[]
  for h in [:4] do
    let mut v := #[0,0,0,0]
    for r in [:6] do
      if r%3 != src || r == seat then continue
      for j in [:12] do
        if j%3 == fold then continue
        let z := edges rows[(stage,r,j,h)]!
        for i in [:4] do
          v := v.set! i (v[i]! + bit z i)
    totals := totals.push v
  return totals

def classify (centers : Array (Array Nat)) (n x : Nat) : Nat := Id.run do
  let mut winners := 0
  let mut best := 4*n*n+1
  for h in [:4] do
    let mut cost := 0
    for i in [:4] do
      let y := centers[h]![i]!
      let delta := if x.testBit i then n-y else y
      cost := cost + delta*delta
    if cost < best then
      best := cost
      winners := 2^h
    else if cost == best then
      winners := winners+2^h
  return winners

def contrasts (rows : Table) (s : Nat) (stage : String) : IO Unit := do
  let mut bits := 0
  let mut changed := 0
  let mut tied := 0
  for j in [:12] do
    for h in [:4] do
      let noise := stage == "noise"
      if !noise && h%2==1 then continue
      let x := rows[((if noise then "direct" else stage),s,j,h)]!
      let y := rows[((if noise then "repeat" else stage),s,j,(if noise then h else h+1))]!
      bits := bits + weight (x ^^^ y)
      if x != y then
        changed := changed+1
        if weight (x ^^^ 6) == weight (y ^^^ 6) then tied := tied+1
  IO.println s!"delta {s} {stage} {bits} {changed} {tied}"

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "csv path")
  let rows ← readData (← IO.FS.readFile path)
  for s in [:6] do
    for a in "noise" :: stages do
      contrasts rows s a
  let mut verdict := true
  for dst in [:3] do
    let mut direct := 0
    let mut reset := 0
    for a in stages do
      for src in [:3] do
        let n := if src == dst then 8 else 16
        for s in [dst,dst+3] do
          for fold in [:3] do
            let centers := prototypes rows a src s fold
            for j in [:12] do
              if j%3 != fold then continue
              for h in [:4] do
                let wins := classify centers n (edges rows[(a,s,j,h)]!)
                let credit := if wins.testBit h then 12 / weight wins else 0
                IO.println s!"decode {a} {src} {s} {j} {h} {wins} {credit}"
                if src != dst then
                  if a=="direct" then direct := direct+credit
                  if a=="reset" then reset := reset+credit
    if direct ≤ 576 || direct ≤ reset then verdict := false
  IO.println (if verdict then "supports" else "refutes")
