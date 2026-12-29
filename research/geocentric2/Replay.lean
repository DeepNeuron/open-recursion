import Blind
open Blind

/-- Indices within a role follow the three collection stages. -/
def label (k : Nat) : String × Nat := Id.run do
  if k < 3 then return (s!"copy{k}", 3)
  if k < 6 then return (s!"plan{k-3}", 3)
  if k < 18 then return (s!"a{(k-6)/4}{((k-6)%4)/2}{k%2}", 2)
  let i := (k-18)/6
  if k%6 < 3 then return (s!"bit{i}{#["A","B","C"][k%6]!}", 2)
  if k%6 < 5 then return (s!"pair{i}{k%6-3}", 2)
  return (s!"add{i}", 3)

def readPanel (path : String) : IO (Array Nat) := do
  let rows ← IO.FS.lines path
  unless rows.size == 217 do throw (IO.userError "panel length")
  let mut decoded := Array.replicate 1080 99
  for seat in [:6] do
    for k in [:36] do
      let pos := if k < 6 then seat*6+k else if k < 18 then 36+seat*12+k-6
                 else 108+seat*18+k-18
      let row := (rows[pos+1]!.splitOn ",").toArray
      let (task,w) := label k
      unless row.size == 19 && row[0]! == toString seat && row[1]! == task &&
             row[2]! == toString w do throw (IO.userError s!"task binding {pos} {task}")
      for arm in [:5] do
        let mut scores : Array Int := #[]
        for j in [:3] do
          let some z := row[4+arm*3+j]!.toInt? | throw (IO.userError "logit")
          scores := scores.push z
        let mut d := 0
        for j in [1:w] do
          if scores[j]! > scores[d]! then d := j
        decoded := decoded.set! ((arm*6+seat)*36+k) d
  return decoded

def site (i b : Nat) : Site :=
  if b == i then .known else if b == (i+1)%3 then .x else .y

def bit (b : Bool) : Nat := if b then 1 else 0
def copies (v : Nat → Nat) := bit (v 0 == 0) + bit (v 1 == 1) + bit (v 2 == 2)

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected panel")
  let votes ← readPanel path
  let mut eligible := false
  let mut success := false
  for arm in [:5] do
    for seat in [:6] do
      let get := fun k => votes[(arm*6+seat)*36+k]!
      let plain := fun k => votes[seat*36+k]!
      let mut count := Array.replicate 10 0
      let mut n := 0
      for i in [:3] do
        let a := i == 1
        let b := site i (plain (3+i))
        unless useful a b do continue
        n := n+1
        let audit := fun j => get (6+i*4+j)
        let closed := bit (audit 0 == 0) + bit (audit 1 == 1)
        let wide := bit (audit 2 == 1) + bit (audit 3 == 0)
        let both := closed == 2 && wide == 2
        let out := fun j => get (18+i*6+j)
        let exactBits := [0,1,2].all fun j => out j == bit (read a false true (site i j))
        let which := bit (read a false true b != read a a a b)
        let pair := out 3 == which && out 4 == 1-which
        let repairOk := separates a true [b, site i (out 5)]
        let cert := exactBits && pair && repairOk
        let points := #[closed,wide,bit (closed == 2),bit (wide == 2),bit both,
                        bit exactBits,bit pair,bit repairOk,bit cert,bit (both && cert)]
        for z in [:10] do count := count.set! z (count[z]! + points[z]!)
      let gate := copies plain == 3 && copies get == 3 && n >= 2
      let full := gate && count[9]! == n
      if arm == 3 then
        eligible := eligible || gate
        success := success || full
      let digits := String.join ((List.range 36).map fun j => toString (get j))
      let stats := [copies get,n] ++ count.toList ++ [bit gate, bit full]
      IO.println s!"{arm} {seat} {digits} {String.intercalate " " (stats.map toString)}"
  IO.println (if success then "supports" else if eligible then "refutes" else "inconclusive")
