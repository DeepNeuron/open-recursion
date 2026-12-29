import Capture
open Capture

-- Orientations share one running count. Compute every prefix imbalance
-- before inspecting any reserve threshold.
def prefixes (m code : Nat) : Array Int := Id.run do
  let mut count := 0
  let mut values := #[0]
  for day in [1:2*m+1] do
    if code.testBit (2*m-day) then count := count+1
    values := values.push ((day : Int) - 2*(count : Int))
  return values

def breach (xs : Array Int) (b : Nat) : Nat :=
  (xs.findIdx? fun d => decide ((b : Int) < d)).getD 0

def calendarRows : IO Unit := do
  for m in [:9] do
    -- Two m-bit loops bound interpreter stack depth at 256 per loop.
    for hi in [:2^m] do
      for lo in [:2^m] do
        let code := hi * 2^m + lo
        let ds := prefixes m code
        if ds.back! != 0 then continue
        let dual := ds.map (fun d => -d)
        let peak := (ds.foldl max 0).toNat
        let other := (dual.foldl max 0).toNat
        for b in [:m+1] do
          IO.println s!"C,{m},{code},{b},{peak},{other},{breach ds b},{breach dual b},{peak-b},{other-b}"

def pair (d : Path) (flip : Bool) : List Path :=
  if flip then [opposite d, d] else [d, opposite d]

def booked (d : Path) (day : Nat) : Nat :=
  if d day < d (day-1) then 1 else 0

def docketRows : IO Unit := do
  for k in [1:9] do
    for rev in [false, true] do
      for x in [false, true] do
        for y in [false, true] do
          let a := if rev then wave k else alternate
          let b := if rev then alternate else wave k
          let paths := pair a x ++ pair b y
          let totals := paths.map fun d =>
            ((List.range (4*k)).map fun i => booked d (i+1)).sum
          let fails := paths.map fun d => breach (Array.ofFn fun i : Fin (4*k+1) => d i.val) (k-1)
          for day in [1:4*k+1] do
            let slots := paths.map fun d => booked d day
            let row := [k, rev.toNat, x.toNat, y.toNat, day] ++ slots ++ totals ++ fails
            IO.println ("D," ++ String.intercalate "," (row.map toString))

def main : IO Unit := do
  calendarRows
  docketRows
