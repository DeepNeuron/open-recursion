import Std

/- Direct replay of binary responses. Does not read scores, request hashes or
   Python results. Integers encode sets, with bit zero the first card or hit. -/
abbrev Key := Nat × String × Nat × Nat × Nat
abbrev Data := Std.TreeMap Key Nat

def readTable (text : String) : IO Data := do
  let mut rows : Data := {}
  for line in (text.trim.splitOn "\n").drop 1 do
    let [s,stage,j,b,k,a,_,_,_] := line.splitOn "," | throw (IO.userError "row")
    let key := (s.toNat!,stage,j.toNat!,b.toNat!,k.toNat!)
    if rows.contains key || a.toNat! > 1 then throw (IO.userError "duplicate or label")
    rows := rows.insert key a.toNat!
  return rows

def factorial (n : Nat) := (List.range n).foldl (fun a b => a*(b+1)) 1

def tailCount (n w : Nat) : Nat := Id.run do
  let mut t := 0
  for k in [w:n+1] do
    t := t + factorial n / (factorial k * factorial (n-k))
  return t

def screening (d : Data) (s : Nat) : IO Bool := do
  let mut hits := 0
  let mut full := 0
  let mut wins := 0
  let mut n := 0
  for j in [:32] do
    let bit := (0x99f64b8a / 2^j) % 2
    let mut card := 0
    for b in [:2] do
      let some a := d[(s,"screen",j,b,0)]? | throw (IO.userError "screen")
      let some z := d[(s,"screen",j,b,1)]? | throw (IO.userError "screen")
      let left := (bit + b) % 2
      if a == left then card := card + 1
      if z != left then card := card + 1
      if b == 0 then
        if a != z then n := n+1
        if card == 2 then wins := wins+1
    if card == 4 then full := full+1
    hits := hits + card
  let tail := tailCount n wins
  let pass := decide (hits ≥ 90 ∧ full ≥ 11 ∧ tail * 120 ≤ 2^n)
  IO.println s!"gate {s} {hits} {full} {n} {wins} {tail} {2^n} {pass.toNat}"
  return pass

def checkpoint (d : Data) (s : Nat) (stage : String) : IO Nat := do
  let mut bits := 0
  let mut cards := 0
  for j in [:24] do
    let mut ok := true
    for i in [:4] do
      let some a := d[(s,stage,j,i/2,i%2)]? | throw (IO.userError "test")
      if (a == 1) == (i == 1 || i == 2) then
        bits := bits + 2^(4*j+i)
      else ok := false
    if ok then cards := cards + 2^j
  IO.println s!"step {s} {stage} {bits} {cards}"
  return cards

def main (args : List String) : IO Unit := do
  let [file] := args | throw (IO.userError "csv path")
  let d ← readTable (← IO.FS.readFile file)
  let mut expected := 768
  for s in [:6] do
    if !(← screening d s) then continue
    expected := expected + 876
    for stage in ["extract", "use"] do
      let mut hits := 0
      for i in [:6] do
        let some a := d[(s,stage,i/2,0,i%2)]? | throw (IO.userError "added rules")
        if (i/2+i)%2 == a then hits := hits+1
      IO.println s!"rules {s} {stage} {hits}"
    let start := (← checkpoint d s "base1") &&& (← checkpoint d s "base2")
    let first ← checkpoint d s "learn1"
    let mut learned := start &&& first
    let mut neutral := start
    let mut last := first
    for i in [1:4] do
      if i > 1 then last ← checkpoint d s s!"learn{i}"
      learned := learned &&& last
      neutral := neutral &&& (← checkpoint d s s!"neutral{i}")
      IO.println s!"alive {s} {i} {learned} {neutral}"
    let restored ← checkpoint d s "remove"
    let event := first &&& ((2^24-1) ^^^ last) &&& neutral &&& restored
    IO.println s!"sets {s} {start} {event}"
  if expected != d.size then throw (IO.userError "wrong size")
