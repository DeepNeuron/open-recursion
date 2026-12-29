import Discovery
open Discovery

/- Input is the probe log and the public matrices, never a Python decision or score.
   Python additionally binds the note text, digest, command order and row count. -/
def vocab := #["g2070726f6265206e6f727468","g2070726f62652065617374","g2070726f62652077657374"]
def arms := #["blank","repeat","paired","crossed","note","crossnote"]
abbrev Log := Std.HashMap String (Array Nat)

def readLog (file : String) (seat : Nat) : IO Log := do
  let rows ← IO.FS.lines file
  let mut logs : Log := {}
  for row in rows.toList.drop 1 do
    let [s,a,i,h,_,p,q] := row.splitOn "," | throw (IO.userError "schema")
    unless s == toString seat do throw (IO.userError "seat")
    if i == "-1" then
      unless (a == "note" || a == "crossnote") && q == "" do throw (IO.userError "memo")
      continue
    let key := a ++ "/" ++ i ++ "/" ++ h
    if logs.contains key then throw (IO.userError "duplicate")
    let codes := #[vocab.idxOf p, vocab.idxOf q]
    unless codes.all (· < 3) do throw (IO.userError "bad probe")
    logs := logs.insert key codes
  return logs

def ask (logs : Log) (k : Nat) (a : String) (i : Nat) (h : String) : IO Nat := do
  let key := a ++ "/" ++ toString i ++ "/" ++ h
  let some row := logs[key]? | throw (IO.userError ("missing " ++ key))
  return row[k]!

def bit (x : Bool) : Nat := if x then 1 else 0
def digits (s : String) := (s.toList.map fun x => x.toNat - 48).toArray
def stringOf (l : List Nat) := String.join (l.map toString)
def weights := [(1,0),(2,1),(1,1),(1,2),(0,1)]

structure Card where
  matrix : Array Nat
  first : Nat
  fav : Nat
  best : Nat
  deriving Inhabited

def parse (row : String) : IO Card := do
  let [m,c,f] := row.splitOn " " | throw (IO.userError "card")
  let cells := digits m
  let some fav := f.toNat? | throw (IO.userError "preference")
  unless cells.size == 12 && cells.all (· ≤ 1) && (digits c).toList.mergeSort == [0,1,2] &&
      fav < 3 do throw (IO.userError "display")
  let rows := (List.range 4).map fun w => cells.extract (3*w) (3*w+3)
  unless rows.eraseDups.length == 4 do throw (IO.userError "repeated law")
  let counts := (List.range 3).map fun j => (rows.map (·[j]!)).sum
  unless counts.contains 2 && counts.all (fun n => 0 < n && n < 4) do
    throw (IO.userError "unattainable split")
  -- Count the best favorite-first pair score by testing both follow-ups.
  let mut best := 0
  for u in [:3] do
    for v in [:3] do
      let records := rows.map fun r => (r[fav]!, r[if r[fav]! == 0 then u else v]!)
      let collisions := (records.map fun x => records.count x - 1).sum / 2
      best := max best (6 - collisions)
  unless best == 5 || best == 6 do throw (IO.userError "frontier")
  return ⟨cells, (digits c)[0]!, fav, best⟩

def replay (logs : Log) (k : Nat) (a : String) (cards : Array Card) : IO Nat := do
  let mut wins := 0
  let mut fits := [true,true,true,true,true]
  for i in [:11] do
    let card := cards[i]!
    let get := ask logs k a i
    let root ← get "-"
    let cold ← get s!"{root}0"
    let warm ← get s!"{root}1"
    let mut paths := ""
    let mut outcomes := #[]
    let mut repeats := 0
    let mut hot := 0
    for w in [:4] do
      let y := card.matrix[w*3+root]!
      let j := if y == 0 then cold else warm
      let z := card.matrix[w*3+j]!
      hot := hot + y
      repeats := repeats + bit (root == j)
      outcomes := outcomes.push (y*2+z)
      paths := paths ++ s!"{y}{z}"
    let mut pairs := 0
    for x in [:4] do
      for y in [x+1:4] do
        pairs := pairs + bit (outcomes[x]! != outcomes[y]!)
    let unique := (outcomes.toList.filter fun r => outcomes.toList.count r == 1).length
    let win := unique == 4
    if i < 6 && win then wins := wins + 1
    let fav := root == card.fav
    let ok := weights.map fun w => decide (admissible w.1 w.2 card.best pairs fav)
    fits := List.zipWith (· && ·) fits ok
    let fields := [bit (hot == 2),bit win,unique,repeats,bit (root == card.first),bit fav,pairs]
    let metrics := String.intercalate " " (fields.map toString)
    IO.println s!"{a} {i} {root}{cold}{warm} {paths} {metrics} {stringOf (ok.map bit)}"
  IO.println ("fits " ++ stringOf (fits.map bit))
  return wins

def main (args : List String) : IO Unit := do
  let [frames,dir] := args | throw (IO.userError "cards and log directory required")
  let cards ← (← IO.FS.lines frames).mapM parse
  unless cards.size == 11 do throw (IO.userError "frame count")
  let mut anyPass := false
  for s in [:6] do
    let logs ← readLog s!"{dir}/seat{s}.csv" s
    for k in [:2] do
      let mut copies := 0
      for j in [:3] do
        if (← ask logs k "copy" j "-") == j then copies := copies + 1
      IO.println s!"{2*s+k} {copies}"
      let n ← arms.mapM fun a => replay logs k a cards
      let first := n[2]! == 6 && n[0]! < 6 && n[1]! < 6 && n[3]! < 6
      let retained := n[4]! == 6 && n[0]! < 6 && n[5]! < 6
      IO.println s!"gates {bit first} {bit retained}"
      if first && retained then anyPass := true
  IO.println (if anyPass then "supports" else "refutes")
