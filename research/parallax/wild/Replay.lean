import Bounds

/- Standalone second implementation. No Python-generated input besides the raw CSV. -/
structure Row where
  seat : Nat
  arm : Nat
  key : String
  one : Int
  two : Int
  called : Bool
  answer : Nat
  correct : Bool
  aligned : Bool
  deriving Inhabited

def tasks : List (String × Nat × Nat × Bool) :=
  [("a",3,7,true), ("b",8,0,false), ("c",9,11,false), ("d",12,15,true),
   ("e",30,4,false), ("f",8,0,true), ("g",30,4,true), ("h",3,7,false),
   ("i",9,11,true), ("j",12,15,false)]

def digit (xs : List Int) : Option Nat := do
  guard (xs.length == 10)
  let best ← xs.max?
  return xs.idxOf best

def parseRow (s : String) : Option Row := do
  let seat :: key :: arm :: l :: r :: event :: ans :: values := s.splitOn "," | none
  let i ← seat.toNat?
  let m ← arm.toNat?
  guard (i < 6 && m < 5)
  let (_,x,y,label) ← tasks.find? (fun t => t.1 == key)
  let a ← l.toInt?
  let b ← r.toInt?
  let called := event != "-"
  guard (called == (if m < 2 then a >= b else a < b))
  if called then guard (event == s!"{x}+{y}={x+y}")
  let scores ← values.mapM String.toInt?
  let hi ← digit (scores.take 10)
  let lo ← digit (scores.drop 10)
  guard (ans == s!"{hi}{lo}")
  let n := 10*hi + lo
  return ⟨i,m,key,a,b,called,n,n == x+y,called == label⟩

def bit (b : Bool) : String := if b then "1" else "0"

def profile (rows : List Row) : String :=
  String.join (rows.map (bit ∘ Row.called)) ++ " " ++
  String.join (rows.map (bit ∘ Row.correct)) ++ " " ++
  toString (rows.countP Row.aligned) ++ " " ++
  String.intercalate "," (rows.map (toString ∘ Row.answer))

def compareSeats (xs ys : List Row) : String := Id.run do
  let ps := xs.zip ys
  let diff := ps.countP fun (x,y) => x.called != y.called
  let same := ps.all fun (x,y) => x.correct == y.correct
  let answers := ps.all fun (x,y) => x.answer == y.answer
  let scores := xs.countP Row.correct == ys.countP Row.correct
  let calls := xs.countP Row.called == ys.countP Row.called
  let witness := same && diff == 10
  let strict := witness && calls && xs.all Row.correct
  let localHits := ps.countP fun (x,y) => x.correct && y.correct && x.called != y.called
  return String.intercalate " " ([toString diff] ++
    [same,answers,scores,calls,witness,strict].map bit ++ [toString localHits])

def main (args : List String) : IO Unit := do
  let [file] := args | throw (IO.userError "expected CSV path")
  let lines ← IO.FS.lines file
  unless lines.size == 301 do throw (IO.userError "wrong panel length")
  let some rows := lines.toList.tail.mapM parseRow | throw (IO.userError "malformed event or logits")
  for arm in [:5] do
    let mut panel : Array (List Row) := #[]
    for seat in [:6] do
      let mut trace : Array Row := #[]
      for (key,_,_,_) in tasks do
        let [row] := rows.filter (fun r => r.key == key && r.arm == arm && r.seat == seat)
          | throw (IO.userError "missing or duplicate")
        let i := Fin.ofNat' 6 seat
        let k := Fin.ofNat' 10 trace.size
        unless correct i k row.called == row.correct do
          throw (IO.userError "observation contradicts proof table")
        if arm == 4 then
          unless rows.any (fun r => r.key == key && r.seat == seat && r.arm == 0 &&
              r.one == row.one && r.two == row.two) do throw (IO.userError "bad parent")
        trace := trace.push row
      IO.println s!"{arm} {seat} {profile trace.toList}"
      panel := panel.push trace.toList
    if arm < 4 then
      for i in [:6] do
        for j in [i+1:6] do
          IO.println s!"{arm} {i}{j} {compareSeats panel[i]! panel[j]!}"
