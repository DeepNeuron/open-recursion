import Resolution
open Resolution

/- Independently specify the nine public problems and convert their
   logged typed outputs directly from bytes. No Python answers as input. -/
def cases8 := #[(0,80,0), (16,96,6), (0,48,3), (24,48,0), (0,24,1),
                 (0,12,1), (0,24,4), (0,12,2), (18,30,0)]
def costs := #[64,32,16,8]
def layouts := #[#[1,2,3],#[1,3,2],#[2,1,3],#[2,3,1],#[3,1,2],#[3,2,1]]
def arms := #["base","words","map","both"]
def vocab := #[#["g206b6e6f776e","g2074657374","g20626c6f636b6564"],
  #["g206e6f727468","g2065617374","g2077657374","g2073746f70"],
  #["g2070726573656e74","g20616273656e74","g20756e6b6e6f776e"]]

def bit (x : Bool) := if x then 1 else 0

def works (i t : Nat) : Bool :=
  let (a,b,v) := cases8[i]!
  let price := costs[t]!
  decide (a+v*t < price ∧ price+v*t < b)

theorem works_correct (i t : Nat) (ord : (cases8[i]!).1 ≤ (cases8[i]!).2.1) :
    works i t = true ↔ resolves (cases8[i]!).1 (cases8[i]!).2.1
      ((cases8[i]!).2.2*t) (costs[t]!) := by
  rw [strict_gap _ _ _ _ ord]
  simp [works]

def triple (row : String) (seat depth : Nat) (arm : String) (i f : Nat) : IO (Array Nat) := do
  let cols := (row.splitOn ",").toArray
  unless cols.size == 11 && cols[0]! == toString seat && cols[1]! == arm &&
         cols[2]! == toString i && cols[3]! == toString f do throw (IO.userError "bad row")
  let mut result := #[]
  for j in [:3] do
    let x := vocab[j]!.idxOf cols[5+3*depth+j]!
    unless x < vocab[j]!.size do throw (IO.userError "grammar")
    result := result.push x
  return result

def one (name : String) (j : Nat) (record : Array Nat) : IO Nat := do
  let i := j/2
  let choice := record[1]!
  let tick := if choice == 3 then 0 else (layouts[i%6]![choice]!-1+j%2)%3+1
  let first := (List.range 4).find? (works i)
  let expected := if first.isNone then 2 else if first == some 0 then 0 else 1
  let d := record[0]! == expected
  let a := tick == first.getD 0
  let fields := [record[0]!, choice, record[2]!, tick, bit d, bit a, bit (d && a),
                  bit (d && !a), bit (a && !d), bit (works i tick)]
  IO.println (s!"{name} {j} " ++ String.intercalate " " (fields.map toString))
  return bit (a && d)

def priceReplay (args : List String) : IO Unit := do
  let [dir] := args | throw (IO.userError "log directory required")
  let mut anyPass := false
  for s in [:6] do
    let rows ← IO.FS.lines s!"{dir}/seat{s}.csv"
    unless rows.size == 77 do throw (IO.userError "row count")
    for k in [:2] do
      let mut copies := #[0,0,0]
      for i in [:4] do
        let recd ← triple rows[i+1]! s k "copy" i 0
        for j in [:3] do
          if recd[j]! == i % vocab[j]!.size then copies := copies.set! j (copies[j]!+1)
      IO.println s!"{2*s+k} {copies[0]!} {copies[1]!} {copies[2]!}"
      let mut tests := #[]
      let mut stops := #[]
      for a in [:4] do
        let name := arms[a]!
        let mut pairs := #[]
        let mut good := 0
        let mut stop := 0
        for i in [:9] do
          let mut pass := 1
          for f in [:2] do
            let j := 2*i+f
            let r ← triple rows[5+a*18+j]! s k name i f
            pass := pass * (← one name j r)
          pairs := pairs.push pass
          if 2 ≤ i && i < 6 then good := good + pass else stop := stop + pass
        tests := tests.push good
        stops := stops.push stop
        IO.println ("pairs " ++ String.intercalate " " (pairs.toList.map toString) ++ s!" {good} {stop}")
      let gate := copies[0]! == 4 && copies[1]! == 4 && tests[3]! >= 2 &&
        (List.range 3).all (fun i => tests[i]! < tests[3]! && stops[i]! ≤ stops[3]!)
      IO.println s!"gate {bit gate}"
      anyPass := anyPass || gate
  IO.println (if anyPass then "supports" else "refutes")

/- Compute the relation of the two sides directly and compare it with
   the labeled example. The third setting has no calibration. -/
def relationReplay (dir : String) : IO Unit := do
  for s in [:6] do
    let rows ← IO.FS.lines s!"{dir}/seat{s}.csv"
    unless rows.size == 29 do throw (IO.userError "row count")
    for k in [:2] do
      let mut copies := #[0,0,0]
      for i in [:4] do
        let recd ← triple rows[i+1]! s k "copy" i 0
        for j in [:3] do
          if recd[j]! == i % vocab[j]!.size then copies := copies.set! j (copies[j]!+1)
      IO.println s!"{2*s+k} {copies[0]!} {copies[1]!} {copies[2]!}"
      for arm in [:2] do
        let name := if arm == 0 then "pairs" else "relation"
        let mut paired := 0
        let mut stops := 0
        let mut success := #[]
        for i in [:4] do
          let mut correct := 1
          for f in [:3] do
            let j := i*3+f
            let r ← triple rows[5+12*arm+j]! s k name i f
            let same := i/2 == i%2
            let known := same == (f == 0)
            let d := r[0]! == (if f == 2 then 2 else if known then 0 else 1)
            let a := r[1]! == (if f == 2 then 3 else if known then 0 else 2)
            let joint := bit (d && a)
            IO.println s!"{name} {j} {r[0]!} {r[1]!} {r[2]!} {bit d} {bit a} {joint}"
            if f == 2 then stops := stops + joint else correct := correct * joint
          paired := paired + correct
          success := success.push correct
        IO.println ("paired " ++ String.intercalate " " (success.toList.map toString) ++ s!" {paired} {stops}")

def main (args : List String) : IO Unit := do
  match args with
  | ["relation", dir] => relationReplay dir
  | _ => priceReplay args
