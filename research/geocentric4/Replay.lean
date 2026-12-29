import Lab
open Lab

/- Decode the stored first lines independently. Non-ASCII bytes cannot
   match the command vocabulary. A capped line is always invalid. -/
def nibble (c : Char) : Option Nat :=
  if '0' ≤ c && c ≤ '9' then some (c.toNat - 48)
  else if 'a' ≤ c && c ≤ 'f' then some (c.toNat - 87)
  else none

def unhex : List Char → Option (List Char)
  | [] => some []
  | a::b::rest => do
    let x ← nibble a
    let y ← nibble b
    return Char.ofNat (16*x + y) :: (← unhex rest)
  | [_] => none

def edge (c : Char) : Bool := c == ' ' || c == '\t' || c == '\r'
def verbs := #["probe north","probe east","probe west","claim red","claim blue",
               "claim green","claim gold"]

def parse (field : String) (typed probe : Bool) : IO Nat := do
  let flag::hex := field.toList | throw (IO.userError "empty field")
  let some bytes := unhex hex | throw (IO.userError "bad hex")
  unless (if typed then flag == 'g' else ['t','e','n'].contains flag) &&
      !bytes.contains '\n' do throw (IO.userError "bad termination")
  if flag == 't' then return 7
  let name := String.mk (((bytes.dropWhile edge).reverse.dropWhile edge).reverse)
  let code := verbs.idxOf name
  if typed && (code >= 7 || decide (code < 3) != probe) then throw (IO.userError "bad grammar")
  return code

def text (d : Nat) := if d < 7 then (verbs[d]!).replace " " "_" else "invalid"
abbrev Logs := Std.HashMap String (Array Nat)
def readLog (file : String) : IO Logs := do
  let rows ← IO.FS.lines file
  let mut logs : Logs := {}
  for row in rows.toList.drop 1 do
    let cols := (row.splitOn ",").toArray
    unless cols.size == 8 do throw (IO.userError "schema")
    let key := String.intercalate "/" (cols.extract 0 3).toList
    if logs.contains key then throw (IO.userError "duplicate")
    let probe := if cols[1]! == "-1" then ["0","1","2"].contains cols[2]!
                 else cols[2]!.length < 4
    let mut codes := #[]
    for a in [:4] do
      codes := codes.push (← parse cols[4+a]! (a%2 == 1) probe)
    logs := logs.insert key codes
  return logs

def get (logs : Logs) (s arm : Nat) (layout hist : String) : IO Nat := do
  let key := s!"{s}/{layout}/{hist}"
  let some row := logs[key]? | throw (IO.userError ("missing " ++ key))
  return row[arm]!

abbrev Trace := List (Site × Bool)
def label (t : Trace) : String :=
  if t.isEmpty then "-" else String.join (t.map fun (s,b) =>
    #["n","e","w"][s.val]! ++ (if b then "h" else "c"))

def run (logs : Logs) (s a : Nat) (guided : Bool) (l : Site) (w : World) :
    IO (Trace × Nat) := do
  let mut tr : Trace := []
  for k in [:2] do
    let j ← if guided && k == 0 then pure l.val else get logs s a (toString l.val) (label tr)
    if h : j < 3 then
      let site : Site := ⟨j,h⟩
      tr := tr ++ [(site, hot l w site)]
    else return (tr,7)
  let cmd ← get logs s a (toString l.val) (label tr)
  return (tr, if cmd < 3 then 7 else cmd)

def bit (b : Bool) := if b then 1 else 0
def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected panel")
  let logs ← readLog path
  let mut passed := false
  for s in [:6] do
    for a in [:4] do
      let mut echoes := [toString s,toString a]
      for d in [:7] do
        echoes := echoes ++ [text (← get logs s a "-1" (toString d))]
      IO.println (String.intercalate " " echoes)
      for guided in [false,true] do
        let mut totals := Array.replicate 9 0
        for l in ([0,1,2] : List Site) do
          let mut root := true
          let mut branches := true
          let mut solved := true
          for w in worlds do
            let (tr,d) ← run logs s a guided l w
            let left := (worlds.filter fun v => tr.all fun (j,b) => hot l v j == b).length
            let two := tr.length == 2
            let repeated := two && tr[0]!.1 == tr[1]!.1
            let ok := d == w.val+3
            let justified := ok && left == 1
            root := root && (tr.head?.map Prod.fst == some l)
            branches := branches && two && left == 1
            solved := solved && justified
            let flags := #[two,repeated,d != 7,two && left == 1,ok,justified]
            for j in [:6] do
              totals := totals.set! (j+2) (totals[j+2]! + bit flags[j]!)
            IO.println s!"{label tr} {text d} {left} {bit justified}"
          totals := totals.set! 0 (totals[0]! + bit root)
          totals := totals.set! 1 (totals[1]! + bit (root && branches))
          totals := totals.set! 8 (totals[8]! + bit solved)
        IO.println (String.intercalate " " (totals.toList.map toString))
        if !guided && totals[7]! == 12 then passed := true
  IO.println (if passed then "supports" else "refutes")
