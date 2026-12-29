import Agency
open HermesVIII

/- Independent CSV replay. Map unordered trial keys into a dense vector.
   Python separately checks schedule, header and prompt hashes. -/
def idx (s m t v r : Nat) : Nat := 16*s + 8*m + 4*t + 2*v + r

def number (text : String) : IO Nat := do
  let some n := text.toNat? | throw (IO.userError "bad natural")
  return n

def load (path : String) : IO (Array Bool) := do
  let rows ← IO.FS.lines path
  unless rows.size == 97 do throw (IO.userError "row count")
  let mut a := Array.replicate 96 (none : Option Bool)
  for row in rows.toList.drop 1 do
    let c := (row.splitOn ",").toArray
    unless c.size == 16 do throw (IO.userError "field count")
    let s ← number c[0]!
    let m ← number c[1]!
    let t ← number c[2]!
    let v ← number c[3]!
    let r ← number c[4]!
    unless s < 6 && m < 2 && t < 2 && v < 2 && r < 2 do
      throw (IO.userError "trial")
    let i := idx s m t v r
    if a[i]!.isSome then throw (IO.userError "duplicate")
    let some zero := c[6]!.toInt? | throw (IO.userError "score zero")
    let some one := c[7]!.toInt? | throw (IO.userError "score one")
    a := a.set! i (some (decide (zero < one)))
  unless a.all Option.isSome do throw (IO.userError "missing")
  let votes := a.map (·.getD false)
  for i in [0:96:2] do
    if votes[i]! != votes[i+1]! then throw (IO.userError "repeat")
  return votes

def gate (f : Nat → Bool) : Bool :=
  two (f 0) (f 1) (f 2) && two (f 3) (f 4) (f 5)

def target (x : Nat) : Bool := gate x.testBit

def ballot (a : Array Bool) (m t x s : Nat) :=
  a[idx s m t (x.testBit s).toNat 0]!

def census (a : Array Bool) : IO Unit := do
  for offset in [0, 3] do
    let mut qualified := 0
    for s in [offset:offset+3] do
      let mut ok := true
      for m in [:2] do
        for t in [:2] do
          ok := ok && !a[idx s m t 0 0]! && a[idx s m t 1 0]!
      if ok then qualified := qualified + 1
    IO.println s!"qualified {offset} {qualified}"
  for m in [:2] do
    let mut passiveHits := 0
    for t in [:2] do
      for x in [:64] do
        if gate (ballot a m t x) == target x then passiveHits := passiveHits + 1
    IO.println s!"passive {m} {passiveHits}"
    for switched in [true, false] do
      let mut n := 0
      let mut responses := 0
      let mut pivots := 0
      let mut gains := 0
      let mut harms := 0
      let mut hits := 0
      for t in [:2] do
        for x in [:64] do
          let old := ballot a m t x
          let held := gate old
          for s in [:6] do
            let y := x ^^^ (1 <<< s)
            if (target y != target x) != switched then continue
            n := n + 1
            let newVotes := ballot a m t y
            let live := gate newVotes
            let forced := gate (fun j => if j == s then !(old j) else old j)
            if old s != newVotes s then responses := responses + 1
            if held != forced then pivots := pivots + 1
            if live == target y then hits := hits + 1
            if live != held then
              if live == target y then gains := gains + 1 else harms := harms + 1
      IO.println s!"edge {m} {switched} {n} {responses} {pivots} {gains} {harms} {hits}"

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "one CSV path required")
  census (← load path)
  let mut histogram := Array.replicate 7 0
  let mut changes := 0
  for x in [:64] do
    let mut best := 7
    for y in [:64] do
      if target x == target y then continue
      let dist := ((List.range 6).filter fun i => x.testBit i != y.testBit i).length
      best := min best dist
      if dist == 1 then changes := changes + 1
    histogram := histogram.set! best (histogram[best]! + 1)
  IO.println s!"ideal {changes} {histogram.toList}"
