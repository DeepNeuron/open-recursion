import Std

abbrev Key := Nat × String × Nat × String
abbrev Ledger := Std.TreeMap Key (Array Nat)
def arms := ["early0","early1","late0","late1","clean"]
def letters := ["A","B","C","D","E","F","G","H"]

def parseLedger (text : String) : IO Ledger := do
  let mut rows : Ledger := {}
  for line in (text.trim.splitOn "\n").drop 1 do
    let v := (line.splitOn ",").toArray
    if v.size != 40 then throw (IO.userError "width")
    let s := v[0]!.toNat!
    let k := v[1]!
    let g := v[2]!.toNat!
    let h := v[3]!
    let key := (s,k,g,h)
    if s ≥ 6 || !letters.contains k || g == 0 || g > 3 || !arms.contains h ||
       rows.contains key then throw (IO.userError "bad row")
    let mut ys := #[]
    for i in [:10] do
      let a := v[10+3*i]!.toInt!
      let b := v[11+3*i]!.toInt!
      let c := v[12+3*i]!.toInt!
      ys := ys.push (if a ≥ b && a ≥ c then 1 else if b ≥ c then 2 else 3)
    rows := rows.insert key ys
    IO.println s!"y {s} {k} {g} {h} {ys.foldl (fun z y => z*10+y) 0}"
  if rows.size != 720 then throw (IO.userError "missing")
  return rows

def alt (g j : Nat) : Nat :=
  match g, j with
  | 1,0 => 2
  | 1,_ => 3
  | 2,0 => 3
  | 2,_ => 1
  | _,0 => 1
  | _,_ => 2

def main (args : List String) : IO Unit := do
  let rows ← parseLedger (← IO.FS.readFile args.head!)
  let mut families : Std.TreeSet Nat := {}
  let mut matched : Nat := 0
  -- For each schedule and stage count {old, other error, correct, both old}.
  let mut counts : Array Int := Array.replicate 120 0
  for s in [:6] do
    for k in letters do
      for g in [1:4] do
        let paths := (arms.map (fun h => rows[(s,k,g,h)]!)).toArray
        let mut prior := true
        let mut fixed := true
        let mut bare := true
        for h in [:5] do
          let a := paths[h]!
          if h < 4 && a[0]! != alt g (h%2) then prior := false
          if a[1]! != g then fixed := false
          if a[2]! != g then bare := false
          if a.extract 6 10 != (paths[4]!).extract 6 10 then
            throw (IO.userError "reset")
        IO.println s!"m {s} {k} {g} {prior.toNat} {fixed.toNat} {bare.toNat}"
        if !(prior && fixed && bare) then continue
        families := families.insert (s%3)
        matched := matched+1
        for a in [:3] do
          for i in [:10] do
            let base := 4*(10*a+i)
            let mut both := true
            for j in [:2] do
              let value := paths[min (2*a+j) 4]![i]!
              let offset := if value == g then 2 else if value == alt g j then 0 else 1
              if offset != 0 then both := false
              let idx := base + offset
              counts := counts.set! idx (counts[idx]!+1)
            if both then counts := counts.set! (base+3) (counts[base+3]!+1)
  for a in [:3] do
    for i in [:10] do
      let j := 4*(10*a+i)
      IO.println s!"c {a} {i} {counts[j]!} {counts[j+1]!} {counts[j+2]!} {counts[j+3]!}"
  let n : Int := 2 * (matched : Int)
  let mut ok := true
  for i in [4,5] do
    let early := counts[4*i]!
    let late := counts[40+4*i]!
    let other := counts[41+4*i]!
    let clean := counts[80+4*i]!
    for ref in [early,other,clean] do
      if 100*late < 100*ref + 5*n then ok := false
    if i == 4 && 100*(late-other) < 100*(counts[52]!-counts[53]!) + 5*n then
      ok := false
  IO.println (if matched < 12 || families.size < 2 then "inconclusive"
              else if ok then "supports" else "refutes")
