import Std

abbrev Ballots := List (String × Nat)

def votes (path : String) : IO (Array Ballots) := do
  let rows ← IO.FS.lines path
  unless rows.size == 715 do throw (IO.userError "row count")
  let mut result : Array Ballots := Array.replicate 6 []
  for line in rows.toList.drop 1 do
    let cols := (line.splitOn ",").toArray
    unless cols.size == 14 do throw (IO.userError "columns")
    let some seat := cols[0]!.toNat? | throw (IO.userError "seat")
    unless seat < 6 do throw (IO.userError "seat")
    let name := cols[2]!
    let wide := name.startsWith "first" || name.startsWith "copy" || name.startsWith "givenfirst"
    let mut scores : Array Int := #[]
    for raw in cols.toList.drop 4 do
      let some n := raw.toInt? | throw (IO.userError "score")
      scores := scores.push n
    let mut best := 0
    for j in [1:(if wide then 9 else 2)] do
      if scores[j]! > scores[best]! then best := j
    result := result.modify seat (fun vs => (name,best)::vs)
  return result

def main (args : List String) : IO Unit := do
  let [file] := args | throw (IO.userError "expected CSV")
  let data ← votes file
  for seat in [:6] do
    let get := fun (t : String) =>
      match data[seat]!.filter (fun (name,_) => name == t) with
      | [(_,v)] => v
      | _ => 99
    let copies := (List.range 9).countP (fun i => get s!"copy{i}" == i)
    let hints := [("first0",0),("first3",3),("first8",8),("survive0",0),("survive1",1)]
    let controls := hints.countP (fun (n,d) => get ("given"++n) == d)
    -- Null, then groups of four: single -, balanced -, single +, balanced +.
    let first := fun (i : Nat) => get s!"first{i}" == (i+3)/4
    let idx := List.range 33
    let mut msg := s!"{seat} {copies} {controls} {idx.countP first}"
    for (name,d) in [("prefix4",0),("prefix8",1),("local",1),("echo",0),("cancel",1),("offset",0)] do
      msg := msg ++ (if get name == d then " 1" else " 0")
    let flip := idx.countP (fun i => get s!"derive{i}" != get s!"survive{i}")
    msg := msg ++ s!" {flip}"
    for arm in ["derive","survive"] do
      let ans := fun (i : Nat) => get (arm ++ toString i)
      let hit := fun (i : Nat) => ans i == i%2
      let joint := idx.countP (fun i => first i && hit i)
      let pairs := (List.range 16).countP (fun i => hit (2*i+1) && hit (2*i+2))
      let yes := idx.countP (fun i => ans i == 1)
      msg := msg ++ s!" {idx.countP hit} {joint} {pairs} {yes}"
    msg := msg ++ " "
    for i in [:33] do
      for name in ["first","derive","survive"] do
        msg := msg ++ toString (get (name ++ toString i))
    IO.println msg
