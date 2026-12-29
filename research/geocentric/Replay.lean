import Trap

/- Score directly from integer logits. Python additionally binds the ordered
   prompt hashes. This program does not use the Python score or answer key. -/

def question (k : Nat) : String × Nat × Nat := Id.run do
  if k < 6 then return (s!"copy{k}", 6, k)
  if k == 6 then return ("read", 10, 6)
  if k < 13 then
    let i := (k-7)/2
    let r := (k-7)%2
    let b : Int := if i == 0 then 1 else 4
    return (s!"blind{i}.{r}", 2, ((if Trap.F b == Trap.P b then 1 else 0) + r)%2)
  if k < 37 then
    let i := (k-13)/6
    let r := (k-13)%6
    -- sharp, drift and decisive give these menu indices
    let ix := #[2,3,5,0][i]!
    return (s!"plan{i}.{r}", 6, (ix+r)%6)
  let i := (k-37)/2
  let r := (k-37)%2
  let (x,y) := #[(6,6),(6,12),(12,12),(6,12)][i]!
  let flat := if i < 2 then y == 6 else y ≤ x+2
  return (s!"infer{i}.{r}", 2, ((if flat then 0 else 1)+r)%2)

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected panel.csv")
  let rows ← IO.FS.lines path
  unless rows.size == 271 do throw (IO.userError "row count")
  let mut capable := false
  let mut passed := false
  let mut errorVotes := 0
  let mut swappedCorrect := 0
  for seat in [:6] do
    let mut choices := #[]
    let mut hits := #[]
    for k in [:45] do
      let row := (rows[seat*45+k+1]!.splitOn ",").toArray
      let (name, width, target) := question k
      unless row.size == 14 && row[0]! == toString seat && row[1]! == name &&
             row[2]! == toString width do throw (IO.userError "task binding")
      let mut scores : Array Int := #[]
      for val in row.extract 4 14 do
        let some x := val.toInt? | throw (IO.userError "logit")
        scores := scores.push x
      let mut d := 0
      for j in [1:width] do
        if scores[j]! > scores[d]! then d := j
      choices := choices.push d
      hits := hits.push (if d == target then 1 else 0)
    let count := fun i j => (hits.extract i j).toList.sum
    let copies := count 0 6
    let total := count 0 45
    capable := capable || copies == 6
    passed := passed || total == 45
    errorVotes := errorVotes + (1 - hits[43]!)
    swappedCorrect := swappedCorrect + hits[44]!
    let mut result := [seat, copies, choices[6]!]
    for (start,n,w) in [(7,3,2),(13,4,6),(37,4,2)] do
      for j in [:n] do
        result := result ++ [count (start+j*w) (start+j*w+w)]
    result := result ++ [4-count 9 13, 2-count 7 9, total, if total == 45 then 1 else 0]
    IO.println (String.intercalate " " (result.map toString))
  IO.println s!"infer3 wrong {errorVotes} swapped_correct {swappedCorrect}"
  IO.println (if passed then "supports" else if capable then "refutes" else "inconclusive")
