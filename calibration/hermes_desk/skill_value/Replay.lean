import Std

/-! Recount from the coded CSV. Python separately checks roster, order,
    body identities and the learning-stage linkage. -/
abbrev Key := Nat × Nat × Nat × Nat × Nat × String
abbrev Answers := Std.TreeMap Key Nat

def readRows (text : String) : IO Answers := do
  let mut data : Answers := {}
  for line in (text.trim.splitOn "\n").drop 1 do
    let [s,f,v,i,o,arm,a,_,_,_] := line.splitOn "," | throw (IO.userError "width")
    let key := (s.toNat!, f.toNat!, v.toNat!, i.toNat!, o.toNat!, arm)
    if data.contains key || a.toNat! > 2 then throw (IO.userError "duplicate or invalid")
    data := data.insert key a.toNat!
  unless data.size == 1632 do throw (IO.userError "panel size")
  return data

def get (data : Answers) (key : Key) : IO Nat := do
  let some a := data.get? key | throw (IO.userError "missing case")
  return a

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "supply responses.csv")
  let data ← readRows (← IO.FS.readFile path)
  for arm in ["absent","correct","unrelated","stale","partial","conflict","learned","memory"] do
    let mut hits := 0
    let mut wins := 0
    let mut losses := 0
    let mut maps := 0
    let mut marks := 0
    let mut flips := 0
    for s in [:6] do
      for f in [:4] do
        for v in [:2] do
          for i in [:2] do
            let target := if i == v then 0 else 1
            let _ ← get data (s,f,v,i,0,"extract")
            for o in [:2] do
              let a ← get data (s,f,v,i,o,arm)
              let b ← get data (s,f,v,i,o,"absent")
              if a == target then
                hits := hits + 1
                if b != target then wins := wins + 1
                if v == 0 && (← get data (s,f,1,i,o,arm)) == 1-target then maps := maps + 1
                if i == 0 && (← get data (s,f,v,1,o,arm)) == 1-target then marks := marks + 1
              else if b == target then losses := losses + 1
              let other ← get data (s,f,v,i,1,arm)
              if o == 0 && a < 2 && other < 2 && a != other then flips := flips + 1
    IO.println s!"{arm} {hits} {wins} {losses} {maps} {marks} {flips}"
