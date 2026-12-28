import Singles
open Matched

def decode (s : String) : IO Grid := do
  unless s.length == 81 && s.toList.all Char.isDigit do
    throw (IO.userError "bad board")
  return (s.toList.map fun c => c.toNat - 48).toArray

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected path to pairs.txt")
  let rows := (← IO.FS.readFile path).trim.splitOn "\n"
  unless rows.length == 218 do throw (IO.userError "expected 218 rows")
  let mut prev := 0
  let mut stalled := 0
  let mut strong := 0
  for row in rows do
    let [id, pos, good, bad, sol] := row.splitOn " " | throw (IO.userError "bad row")
    let some idx := id.toNat? | throw (IO.userError "bad id")
    let some i := pos.toNat? | throw (IO.userError "bad position")
    let a ← decode good
    let b ← decode bad
    let w ← decode sol
    let g := a.setIfInBounds i 0
    let d := readAt b i
    unless prev ≤ idx && idx < 500 && i < 81 && digits.contains d &&
      readAt a i == readAt w i && d != readAt w i &&
      b == g.setIfInBounds i d && (options g i).contains d &&
      witness g w && only w 82 g do
      throw (IO.userError s!"invalid pair {idx}")
    for hidden in [false, true] do
      let x := state a hidden
      let y := state b hidden
      unless (x == .solved || x == .stall) &&
          (y == .stall || (hidden && y == .fail)) do
        throw (IO.userError s!"unexpected propagation outcome {idx}")
      if x == .stall && y == .stall then
        if hidden then strong := strong + 1 else stalled := stalled + 1
    prev := idx + 1
  unless stalled == 212 && strong == 19 do
    throw (IO.userError s!"unexpected stall counts {stalled}, {strong}")
  IO.println s!"Both stalled: review {stalled}, with hidden singles {strong}"
  IO.println "Lean checked 218 witnesses, unique sources and incompatible twins"
