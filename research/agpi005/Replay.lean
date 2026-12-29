import Std

-- Separate readout of the raw CSV. Python validates the schedule and hashes.
abbrev Votes := List (Nat × String × Nat)

def readVotes (path : String) : IO (Array Votes) := do
  let lines ← IO.FS.lines path
  unless lines.size == 523 do throw (IO.userError "row count")
  let mut votes : Array Votes := Array.replicate 6 []
  for row in lines.toList.drop 1 do
    let cols := (row.splitOn ",").toArray
    unless cols.size == 14 do throw (IO.userError "columns")
    let some s := cols[0]!.toNat? | throw (IO.userError "seat")
    let some r := cols[1]!.toNat? | throw (IO.userError "rotation")
    let t := cols[2]!
    let full := t.startsWith "copy" || t.startsWith "shape"
    unless s < 6 && r < 2 && (!full || r == 0) do throw (IO.userError "index")
    let mut scores : Array Int := #[]
    for str in cols.toList.drop 4 do
      let some n := str.toInt? | throw (IO.userError "score")
      scores := scores.push n
    let mut top := 0
    let width := if full then 10 else 2
    for j in [1:width] do
      if scores[j]! > scores[top]! then top := j
    let ans := if r == 0 then top else 1-top
    votes := votes.modify s (fun vs => (r,t,ans)::vs)
  return votes

-- Exactly one matching pair per four pair comparisons.
def arms : List (List (String × Nat)) :=
  let pairs := ["0100","0101","0110","0111","0200","0201","0210","0211",
                "1200","1201","1210","1211"]
  let common := fun (s : String) =>
    (List.range 7).map (fun i => (s ++ toString i, if i == 3 then 0 else 1))
  [[("given0",0),("given1",1)], common "raw",common "sets",
   [("must0",0),("must1",0),("must2",0)],
   pairs.map (fun t => ("pair" ++ t, if ["0100","0210","1211"].contains t then 1 else 0)),
   [("decoy0",0),("decoy1",0),("decoy2",0)]]

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected CSV")
  let rows ← readVotes path
  for i in [:6] do
    let vs := rows[i]!
    let get := fun (r : Nat) (n : String) =>
      match vs.filter (fun (a,b,_) => a == r && b == n) with
      | [(_,_,v)] => v
      | _ => 99
    let keys := [("00",2,3),("01",3,4),("10",2,3),("11",4,6),("20",3,4),("21",4,6)]
    let copies := (List.range 7).countP (fun j => get 0 s!"copy{j}" == j)
    let mut ph := 0
    let mut kh := 0
    let mut both := 0
    for (s,p,k) in keys do
      let x := get 0 ("shape"++s++"p")
      let y := get 0 ("shape"++s++"k")
      if x == p then ph := ph+1
      if y == k then kh := kh+1
      if x == p && y == k then both := both+1
    let mut msg := s!"{i} {copies} {ph} {kh} {both}"
    for group in arms do
      for r in [:2] do
        let hits := group.countP (fun (n,v) => get r n == v)
        msg := msg ++ s!" {hits}"
    for group in arms do
      let same := group.countP (fun (n,_) => get 0 n == get 1 n)
      msg := msg ++ s!" {same}"
    for repair in [false,true] do
      for name in ["raw","sets"] do
        for r in [:2] do
          let a := fun (j : Nat) => get r (name++toString j)
          let success := if repair then a 4 == 1 && a 5 == 1 && a 6 == 1
                         else a 0 == 1 && a 1 == 1 && a 2 == 1 && a 3 == 0
          msg := msg ++ (if success then " 1" else " 0")
    for r in [:2] do
      for x in [:2] do
        for y in [:2] do
          for z in [:2] do
            let a := get r s!"pair01{x}{y}"
            let b := get r s!"pair02{x}{z}"
            let c := get r s!"pair12{y}{z}"
            msg := msg ++ s!" {a}{b}{c}"
    IO.println msg
