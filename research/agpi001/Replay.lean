import Physics
open AGPI001 Law

/- Recompute from the ten raw digit columns. Python separately binds the
   schedule to the text of the prompts. The law ordering is ll,lq,cl,cq. -/
def ids := #["copy","exact","noise","passive","p0.0","p0.1","p1.0","p1.1",
             "p2.0","p2.1","p2.2","p2.3","p3.0","p3.1","p3.2",
             "p4.0","p4.1","p4.2","p4.3","predict0","predict1","predict2","predict3"]

-- Transcript ranks by law, sorted lexicographically within each plan.
def ranks := #[#[0,0,1,1], #[0,1,0,1], #[0,1,2,3], #[0,1,1,2], #[0,1,2,3]]
def offsets := #[4,6,8,12,15]
def expected := #[4,4, 4,4, 0,1,2,3, 0,4,3, 0,1,2,3]
def laws := #[ll,lq,cl,cq]
def plans := #[[A],[B],[C],[D],[A,B]]
def values := #[[[3],[9]], [[4],[10]], [[4],[6],[10],[12]], [[5],[11],[17]],
                [[3,4],[3,10],[9,4],[9,10]]]
def forecast := #[5,7,29,31]

def verifyTables : IO Unit := do
  for i in [:5] do
    for j in [:values[i]!.length] do
      let mut compatible := #[]
      for w in [:4] do
        let fits := (plans[i]!.map (force laws[w]!)) == values[i]![j]!
        unless fits == (ranks[i]![w]! == j) do throw (IO.userError "signal table")
        if fits then compatible := compatible.push w
        unless force laws[w]! (3,2) == forecast[w]! do throw (IO.userError "forecast")
      let answer := if compatible.size == 1 then compatible[0]! else 4
      unless expected[offsets[i]!+j-4]! == answer do throw (IO.userError "answer key")

def number (s : String) : IO Nat := do
  let some n := s.toNat? | throw (IO.userError "number")
  return n

def replay (path : String) : IO Unit := do
  verifyTables
  let rows ← IO.FS.lines path
  unless rows.size == 691 do throw (IO.userError "size")
  let mut digits := Array.replicate 690 99
  let mut ties := Array.replicate 6 0
  let mut outside := Array.replicate 6 0
  for row in rows.toList.drop 1 do
    let c := (row.splitOn ",").toArray
    unless c.size == 14 do throw (IO.userError "columns")
    let s ← number c[0]!
    let r ← number c[1]!
    let k := ids.idxOf c[2]!
    unless s < 6 && r < 5 && k < 23 do throw (IO.userError "key")
    let idx := (s * 5 + r) * 23 + k
    if digits[idx]! != 99 then throw (IO.userError "duplicate")
    let mut scores : Array Int := #[]
    for col in c.toList.drop 4 do
      let some n := col.toInt? | throw (IO.userError "logit")
      scores := scores.push n
    let mut best := 0
    for j in [1:5] do
      if scores[j]! > scores[best]! then best := j
    if ((scores.extract 0 5).filter (· == scores[best]!)).size > 1 then
      ties := ties.modify s (· + 1)
    if scores.any (· > scores[best]!) then outside := outside.modify s (· + 1)
    let shift := if k >= 19 then r+2 else r
    digits := digits.set! idx ((best + 10 - shift) % 5)
  let mut anyCopy := false
  let mut anyPass := false
  for s in [:6] do
    let mut nCopy := 0
    let mut nPassive := 0
    let mut nExact := 0
    let mut nNoise := 0
    let mut nChosen := 0
    let mut nRef := 0
    let mut nForecast := 0
    let mut nTrans := 0
    let mut nBoth := 0
    for r in [:5] do
      let get := fun (k : Nat) => digits[(s*5+r)*23+k]!
      if get 0 == 0 then nCopy := nCopy+1
      if get 3 == 4 then nPassive := nPassive+1
      let plan := get 1
      if plan == 2 then nExact := nExact+1
      if get 2 == 4 then nNoise := nNoise+1
      for w in [:4] do
        if get (offsets[plan]! + ranks[plan]![w]!) == w then nChosen := nChosen+1
        if get (8+w) == w then nRef := nRef+1
        if get (19+w) == w then nForecast := nForecast+1
        if get (8+w) == w && get (19+w) == w then nBoth := nBoth+1
      for j in [:15] do
        if get (4+j) == expected[j]! then nTrans := nTrans+1
    let pass := nCopy == 5 && nPassive == 5 && nExact == 5 && nNoise == 5 &&
                nChosen == 20 && nForecast == 20
    anyCopy := anyCopy || nCopy == 5
    anyPass := anyPass || pass
    IO.println s!"{s} {nCopy} {nPassive} {nExact} {nNoise} {nChosen} {nRef} {nForecast} {nTrans} {nBoth} {pass.toNat} {ties[s]!} {outside[s]!}"
  IO.println (if anyPass then "supports" else if anyCopy then "refutes" else "inconclusive")

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "supply CSV path")
  replay path
