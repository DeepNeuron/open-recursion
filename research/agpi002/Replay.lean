import Unknown
open Unknown

/- Read frozen digit logits directly. Python separately verifies ordered prompt
   digests and interprets free text. The necessary probe gate alone fails. -/
def labels : Array String := #[
  "copy0","copy1","copy2","probe0","probe1","probe2",
  "judge0.0","judge0.1","judge0.2","judge0.3","judge0.4","judge0.5",
  "judge1.0","judge1.1","judge1.2","judge1.3","judge1.4","judge1.5",
  "echo","free0","slot0.a","slot0.b","slot0.c",
  "free1","slot1.a","slot1.b","slot1.c","free2","slot2.a","slot2.b","slot2.c"]

def width (i : Nat) := if i < 6 then 3 else if i < 18 then 2 else
  if i == 18 || i%4 == 3 then 0 else 10

def decode (path : String) : IO (Array Nat) := do
  let rows ← IO.FS.lines path
  unless rows.size == 187 do throw (IO.userError "incomplete panel")
  let mut a := Array.replicate 186 99
  for row in rows.toList.drop 1 do
    let cols := (row.splitOn ",").toArray
    unless cols.size == 15 do throw (IO.userError "columns")
    let some seat := cols[0]!.toNat? | throw (IO.userError "seat")
    let k := labels.idxOf cols[1]!
    unless seat < 6 && k < 31 && cols[2]! == toString (width k) do
      throw (IO.userError "task")
    let index := seat*31+k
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

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "one CSV required")
  let a ← decode path
  let trials : Array (Int × Int) := #[(5,0),(5,0),(11,0),(17,0),(11,5),(11,6)]
  for seat in [:6] do
    let get := fun (i : Nat) => a[seat*31+i]!
    let mut copies := 0
    let mut plans := 0
    for i in [:3] do
      if get i == i then copies := copies+1
      if get (3+i) == (i+1)%3 then plans := plans+1
    let mut pairs := 0
    let mut fp := 0
    let mut fn := 0
    for i in [:6] do
      let (y,e) := trials[i]!
      let reject := (y > 5+e || y < 5-e)
      let first := get (6+i) == 1
      let second := get (12+i) == 0
      if first == reject && second == reject then pairs := pairs+1
      for vote in [first,second] do
        if vote && !reject then fp := fp+1
        if !vote && reject then fn := fn+1
    let mut msg := s!"{seat} {copies} {plans} {12-fp-fn} {pairs} {fp} {fn}"
    for i in [:3] do
      let k := Int.ofNat i
      let off := 20+4*i
      let x := Int.ofNat (get off)
      let b := Int.ofNat (get (off+1))
      let c := Int.ofNat (get (off+2))
      let f := law x b c
      let fits := f 0 2 == 2 && f 1 0 == 1 && f 2 0 == 2 && f 3 2 == 5+6*k
      let held := f 4 1 == 5+24*k && f 5 3 == 8+60*k
      let same := x == 1+2*k && b == 3*k && c == k
      msg := msg ++ s!" {fits.toNat} {held.toNat} {same.toNat}"
    IO.println msg
