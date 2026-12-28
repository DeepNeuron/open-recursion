import Std

/- Direct replay of binary responses. Does not read scores, request hashes or
   Python results. Integers encode sets, with bit zero the first card or hit. -/
abbrev Key := Nat × String × Nat × Nat × Nat × Nat
abbrev Data := Std.TreeMap Key Nat

def readTable (text : String) : IO Data := do
  let mut rows : Data := {}
  for line in (text.trim.splitOn "\n").drop 1 do
    let [s,stage,j,t,b,k,a,_,_,_] := line.splitOn "," | throw (IO.userError "row")
    let key := (s.toNat!,stage,j.toNat!,t.toNat!,b.toNat!,k.toNat!)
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
    let bit := (0x48d88ff4 / 2^j) % 2
    let mut card := 0
    for b in [:2] do
      let some a := d[(s,"screen",j,0,b,0)]? | throw (IO.userError "screen")
      let some z := d[(s,"screen",j,0,b,1)]? | throw (IO.userError "screen")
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

def block (d : Data) (s : Nat) (stage : String) (j t : Nat) : IO Nat := do
  let mut bits := 0
  for i in [:4] do
    let some a := d[(s,stage,j,t,i/2,i%2)]? | throw (IO.userError "missing answer")
    let gold := (#[0,1,1,0] : Array Nat)[i]!
    if a == gold then bits := bits + 2^i
  return bits

def stable (d : Data) (s : Nat) (stage : String) (n : Nat) : IO (List Nat) := do
  let mut result := []
  for j in [:n] do
    let a ← block d s (stage ++ "1") j 0
    let b ← block d s (stage ++ "2") j 0
    if a == 15 && b == 15 then result := j :: result
  return result.reverse

def bits (indices : List Nat) := indices.foldl (fun a i => a + 2^i) 0

def arms := ["raw","repeat","compact","system","focus","echo","route","reverse","wrong"]

def checkCards (d : Data) (s j : Nat) : IO Bool := do
  let mut trial := #[]
  for arm in arms do
    let mut m := 0
    for t in [:4] do
      m := m + 16^t * (← block d s arm j t)
    trial := trial.push m
    IO.println s!"mask {s} {j} {arm} {m}"
  let lost := trial[0]! % 16 != 15 && trial[1]! % 16 != 15
  let mut successes := 0
  for i in [:arms.length] do
    if lost && trial[i]! == 65535 then successes := successes + 2^i
  IO.println s!"rescue {s} {j} {lost.toNat} {successes}"
  return lost && trial[4]! == 65535

def main (args : List String) : IO Unit := do
  let [file] := args | throw (IO.userError "csv path")
  let d ← readTable (← IO.FS.readFile file)
  let mut expected := 768
  let mut witnesses := 0
  for s in [:6] do
    if !(← screening d s) then continue
    expected := expected + 320
    let old ← stable d s "base" 24
    let new ← stable d s "acquire" 16
    let picked := if new.length ≥ 3 then new.take 3 else []
    IO.println s!"sets {s} {bits old} {bits new} {bits picked}"
    if picked.isEmpty then continue
    for j in old do
      expected := expected + 144
      if ← checkCards d s j then witnesses := witnesses + 1
  if expected != d.size then throw (IO.userError "size mismatch")
  IO.println s!"witnesses {witnesses}"
