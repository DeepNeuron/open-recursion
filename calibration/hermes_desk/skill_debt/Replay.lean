import Std

/-! Rebuild the response lattice from raw labels. Uses bitsets for hits,
    and arithmetic family masks instead of Python sets and tuples. -/
abbrev Key := Nat × Nat × String × Nat × Nat
abbrev Labels := Std.TreeMap Key Nat

def parseRows (text : String) : IO Labels := do
  let mut rows : Labels := {}
  for line in (text.trim.splitOn "\n").drop 1 do
    let [s,w,arm,m,i,a,_,_,_] := line.splitOn "," | throw (IO.userError "width")
    let key := (s.toNat!,w.toNat!,arm,m.toNat!,i.toNat!)
    if rows.contains key || a.toNat! > 2 then throw (IO.userError "bad key or label")
    rows := rows.insert key a.toNat!
  unless rows.size == 4512 do throw (IO.userError "panel size")
  return rows

def hits (data : Labels) (s w : Nat) (arm : String) (mask : Nat) : IO Nat := do
  let mut result := 0
  for i in [:8] do
    let some a := data.get? (s,w,arm,mask,i) | throw (IO.userError "missing probe")
    -- First world's fixed key is 0,1,1,0,0,1,1,0. Second world complements it.
    let target := if i % 4 == 1 || i % 4 == 2 then 1-w else w
    if a == target then result := result + 2^i
  return result

def count (bits : Nat) : Nat := Id.run do
  let mut n := 0
  for i in [:8] do
    if bits.testBit i then n := n+1
  return n

def accept (mode : String) (v old new : Nat) : Bool :=
  let a := old &&& v
  let b := new &&& v
  match mode with
  | "visible" => decide (count a ≤ count b)
  | "strict" => decide (count a < count b)
  | "preserve" => a &&& b == a
  | "total" => decide (count old ≤ count new)
  | "full_preserve" => old &&& new == old
  | _ => false

def orders : List (List Nat) :=
  let xs := [0,1,2,3]
  xs.flatMap fun i => (xs.erase i).flatMap fun j =>
    ((xs.erase i).erase j).map fun k => [i,j,k,6-i-j-k]

def masks (states : Array Nat) (v : Nat) (mode : String) (order : List Nat) : List Nat :=
  order.foldl (fun ms i =>
    let m := ms.head!
    let next := m + 2^i
    (if accept mode v states[m]! states[next]! then next else m) :: ms) [0] |>.reverse

def row (states : Array Nat) (v : Nat) (mode : String) (s w : Nat)
    (order : List Nat) : List Int :=
  let path := masks states v mode order
  let seen := path.map fun m => count (states[m]! &&& v)
  let hidden := path.map fun m => count (states[m]! &&& (255-v))
  let under := path.find? fun m => count (states[m]! &&& (255-v)) < hidden.head!
  let first := count (under.getD 0)
  let closing := decide (hidden.getLast! < hidden.head!)
  let cost := (count states[path.getLast!]! : Int) - count states[0]!
  ([s,w] ++ order ++ path ++ seen ++ hidden ++ (path.map fun m => states[m]!) ++
    [first, closing.toNat, (closing && decide (first ≥ 2)).toNat]).map Int.ofNat ++ [cost]

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "supply responses.csv")
  let data ← parseRows (← IO.FS.readFile path)
  for s in [:6] do
    for w in [:2] do
      let _ ← hits data s w "extract" 0
      for arm in ["learned", "oracle", "sham"] do
        let mut states := #[← hits data s w "empty" 0]
        for m in [1:16] do
          states := states.push (← hits data s w arm m)
        for (split, v) in [("01",15), ("02",51), ("03",195), ("12",60), ("13",204), ("23",240)] do
          for mode in ["visible","strict","preserve","total","full_preserve"] do
            if split != "02" && mode != "visible" then continue
            for order in orders do
              let values := String.intercalate " " ((row states v mode s w order).map toString)
              IO.println s!"{split} {mode} {arm} {values}"
