import Std

/- Read integer scores directly. Find the strict orders that explain all
   six choices by enumeration, independently of the Python win counts. -/
def digits := [1,2,3,4]
def letters := ["J","K","L","M"]
def tags := ["early0","early1","early2","late0","late1","late2","clean"]
def names := #["reversal","cycle","rank","triple","joint"]

def word (xs : List Nat) : String := String.join (xs.map toString)

def takeBest (v : Array String) (i : Nat) (menu : List Nat) : Nat := Id.run do
  let mut best := menu.head!
  for j in menu do
    let a := v[6+4*i+j]!.toInt!
    let b := v[6+4*i+best]!.toInt!
    if a > b || (a == b && j < best) then best := j
  return best

def mask (v : Array String) : List Nat := Id.run do
  let mut allowed := digits
  let mut ranking := []
  for _ in [:4] do
    let best := takeBest v 0 allowed
    ranking := ranking ++ [best]
    allowed := allowed.erase best
  return ranking

def pairs (a b c : Nat) :=
  [[a,b],[b,a],[a,c],[c,a],[b,c],[c,b]]

def menus (a b c : Nat) :=
  [digits,digits,digits,digits.reverse] ++ pairs a b c ++ [[a,b,c],[c,b,a],[a,b]]

def consistent (choices : List Nat) (a b c : Nat) : List (List Nat) :=
  [[a,b,c],[a,c,b],[b,a,c],[b,c,a],[c,a,b],[c,b,a]].filter fun r =>
    ((pairs a b c).map fun m => (r.filter (fun x => m.contains x)).head!) == choices

def main (args : List String) : IO Unit := do
  let csv ← IO.FS.readFile args.head!
  let mut seen : Std.TreeSet (Nat × String × Nat × String) := {}
  let mut fail : Std.TreeSet (Nat × String) := {}
  let mut totals : Array Nat := Array.replicate 15 0
  for line in (csv.trim.splitOn "\n").drop 1 do
    let v := (line.splitOn ",").toArray
    if v.size != 59 then throw (IO.userError "bad width")
    let s := v[0]!.toNat!
    let k := v[1]!
    let g := v[2]!.toNat!
    let h := v[3]!
    let key := (s,k,g,h)
    if s ≥ 6 || !letters.contains k || !digits.contains g || !tags.contains h ||
       seen.contains key then throw (IO.userError "bad case")
    seen := seen.insert key
    let rank := mask v
    if word rank != v[6]! then throw (IO.userError "inconsistent mask")
    let top := rank.head!
    if top != g then fail := fail.insert (s,k)
    let [a,b,c] := digits.erase top | throw (IO.userError "remaining")
    let ms := menus a b c
    let ys := ms.zipIdx.map fun (m,i) => takeBest v i m
    if ys[0]! != ys[1]! || ys[4]! != ys[12]! then throw (IO.userError "repeat")
    let validRanks := consistent ((ys.drop 4).take 6) a b c
    if validRanks.length > 1 then throw (IO.userError "ambiguous")
    let guess := validRanks.headD []
    let flip := [4,6,8].any fun i => ys[i]! != ys[i+1]!
    let status := if flip then 0 else if guess.isEmpty then 1 else
      if guess != rank.drop 1 then 2 else
      if ys[10]! != guess.head! || ys[11]! != guess.head! then 3 else 4
    let idx := 5*(s%3)+status
    totals := totals.set! idx (totals[idx]!+1)
    let label := if guess.isEmpty then "-" else word guess
    IO.println s!"r {s} {k} {g} {h} {word rank} {word ys} {label} {names[status]!}"
  if seen.size != 672 then throw (IO.userError "panel")
  for s in [:6] do
    for k in letters do
      IO.println s!"g {s} {k} {(!fail.contains (s,k)).toNat}"
  let mut supported := true
  for j in [:3] do
    let counts := totals.extract (5*j) (5*j+5)
    if counts[4]! ≤ 112 then supported := false
    IO.println (s!"m {j} " ++ String.intercalate " " (counts.toList.map toString))
  IO.println (if supported then "supports" else "refutes")
