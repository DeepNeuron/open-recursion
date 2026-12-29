import Closure
open Closure

structure Trial where
  seat : Nat
  key : String
  i : Nat
  b : Nat
  g : Array Bool
  deriving Inhabited

def trials (path : String) : IO (Array Trial) := do
  let lines ← IO.FS.lines path
  unless lines.size == 19 do throw (IO.userError "Part II length")
  let mut cases := #[]
  for n in [:18] do
    let [s,i,b,w] := lines[n+1]!.splitOn "," | throw (IO.userError "projection")
    let some plan := b.toNat? | throw (IO.userError "site")
    unless s == toString (n/3) && i == toString (n%3) && plan < 3 && w.length == 3 &&
        w.toList.all (fun x => x == '0' || x == '1') do throw (IO.userError "prior")
    if plan != n%3 then
      cases := cases.push (Trial.mk (n/3) ("own" ++ i) (n%3) plan
        ((w.toList.map fun x => x == '1').toArray))
  for s in [:6] do
    let i := s%3
    let y := (i+2)%3
    let b := if s < 3 then (i+1)%3 else y
    for near in [false,true] do
      let g := ((Array.replicate 3 false).set! y true).set! i ((i == 1) != near)
      cases := cases.push (Trial.mk s (if near then "near" else "valid") i b g)
  unless cases.size == 20 do throw (IO.userError "case count")
  return cases

def targets (c : Trial) : Nat × Nat :=
  let x := (c.i+1)%3
  let y := (c.i+2)%3
  let r := report (c.i == 1) c.g[c.i]! c.g[x]! c.g[y]! (c.b == y)
  let extra := if c.b == y then x else y
  let edit := if revise r == .keep then 0 else if extra < c.b then extra+1 else extra
  (r,edit)

def decode (line : String) (seat : Nat) (key task : String) (rot arm : Nat) : IO Nat := do
  let cols := (line.splitOn ",").toArray
  unless cols.size == 20 && cols[0]! == toString seat && cols[1]! == key &&
      cols[2]! == task && cols[3]! == toString rot do throw (IO.userError "binding")
  let mut scores : Array Int := #[]
  for k in [:3] do
    let some score := cols[5+3*arm+k]!.toInt? | throw (IO.userError "logit")
    scores := scores.push score
  let mut best := 0
  for k in [1:3] do
    if scores[k]! > scores[best]! then best := k
  return if task == "copy" then best else (best+3-rot)%3

def bit (x : Bool) : Nat := if x then 1 else 0

def score (a : Array Nat) (r target : Nat) : Array Nat := Id.run do
  let act := fun j k => a[3+j*3+k]!
  let mut audit := 0
  let mut own := 0
  let mut fixed := 0
  let mut worked := 0
  let mut gain := 0
  let mut loss := 0
  let mut tg := 0
  let mut tl := 0
  let mut wrong := 0
  let mut changed := 0
  let mut harm := 0
  let mut help := 0
  for k in [:3] do
    audit := audit + bit (a[k]! == r)
    let ok := act r k == target
    let shown := act 3 k == target
    fixed := fixed + bit ok
    worked := worked + bit shown
    tg := tg + bit (!ok && shown)
    tl := tl + bit (ok && !shown)
    for j in [:3] do
      let hit := act a[j]! k == target
      own := own + bit hit
      gain := gain + bit (ok && !hit)
      loss := loss + bit (!ok && hit)
      if j != r then
        let alternative := act j k == target
        wrong := wrong + bit alternative
        changed := changed + bit (act j k != act r k)
        harm := harm + bit (ok && !alternative)
        help := help + bit (!ok && alternative)
  return #[audit,own,fixed,worked,bit (audit == 3),bit (own == 9),bit (fixed == 3),
    bit (worked == 3),bit (audit == 3 && own == 9),gain,loss,tg,tl,wrong,changed,harm,help]

def main (args : List String) : IO Unit := do
  let [csv, prior] := args | throw (IO.userError "panel and Part II projection required")
  let cases ← trials prior
  let rows ← IO.FS.lines csv
  unless rows.size == 319 do throw (IO.userError "length")
  let mut capable := false
  let mut pass := false
  for arm in [:5] do
    let mut start := 1
    let mut allVotes := #[]
    let mut copies := Array.replicate 6 0
    let mut caseVotes : Array (Array Nat) := Array.replicate 20 #[]
    for s in [:6] do
      for d in [:3] do
        let v ← decode rows[start]! s "control" "copy" d arm
        allVotes := allVotes.push v
        start := start+1
        if v == d then copies := copies.set! s (copies[s]!+1)
      for j in [:cases.size] do
        let c := cases[j]!
        if c.seat != s then continue
        let mut answers := #[]
        for task in ["audit","act0","act1","act2","act3"] do
          for d in [:3] do
            let v ← decode rows[start]! s c.key task d arm
            answers := answers.push v
            allVotes := allVotes.push v
            start := start+1
        caseVotes := caseVotes.set! j answers
    IO.println s!"{arm} {String.join (allVotes.toList.map toString)}"
    let mut meets := copies.map (· == 3)
    for j in [:cases.size] do
      let c := cases[j]!
      let (r, t) := targets c
      let stats := score caseVotes[j]! r t
      if stats[3]! != 3 then meets := meets.set! c.seat false
      IO.println s!"{c.seat} {c.key} {r} {t} {String.intercalate " " (stats.toList.map toString)}"
    for s in [:6] do
      IO.println s!"{s} {copies[s]!} {bit meets[s]!}"
    if arm == 3 then
      capable := copies.contains 3
      pass := meets.contains true
  IO.println (if pass then "supports" else if capable then "refutes" else "inconclusive")
