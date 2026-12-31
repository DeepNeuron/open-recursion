import Recovery

namespace Replay

/-- Graph method, independent of the Python linear-order scorer.
    Trinary edge codes mean absent, lower index chosen, higher chosen. -/
def pairs := #[(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)]

def linked (r : Array Nat) (i j : Nat) := r[i]! &&& (1 <<< j) != 0

def closure (code : Nat) : Nat := Id.run do
  let mut r := #[0,0,0,0]
  for i in [0:6] do
    let (a,b) := pairs[i]!
    let d := code / 3^(5-i) % 3
    if d != 0 then
      let (s,t) := if d == 1 then (a,b) else (b,a)
      r := r.set! s (r[s]! ||| (1 <<< t))
  -- Non-reflexive initialization preserves detectable cycles.
  for k in [0:4] do
    for i in [0:4] do
      if linked r i k then r := r.set! i (r[i]! ||| r[k]!)
  for i in [0:4] do
    if linked r i i then return 0
  if linked r 0 3 then return 1
  if linked r 3 0 then return 2
  return 3

def removed := #[(0,0),(1,1),(2,1),(4,1),(3,2),(5,2),(6,2)]

/-- Three base-seven digits, projected once per source mask. -/
def project (half mask : Nat) : Nat := Id.run do
  let mut result := 0
  for i in [0:3] do
    let d := half / 7^(2-i) % 7
    let absent := d == 0 || mask &&& (1 <<< ((d-1)%3)) != 0
    result := 3*result + if absent then 0 else if d < 4 then 1 else 2
  return result

def verdict (x y k : Nat) : Char :=
  if x ≤ k then (if y ≤ k then '?' else 'X') else (if y ≤ k then 'Y' else '!')

def emit : IO Unit := do
  let reach := (Array.range 729).map closure
  let partials := (Array.range 343).map fun i => removed.map fun p => project i p.1
  let names := (Array.range 343).map fun i => s!"{i/49}{i/7%7}{i%7}"
  for a in [0:343] do
    let mut buf := ""
    for b in [0:343] do
      -- Dropping all groups allows either ranking at cost three.
      let mut x := 3
      let mut y := 3
      for i in [0:7] do
        let flags := reach[27 * partials[a]![i]! + partials[b]![i]!]!
        let cost := removed[i]!.2
        if flags &&& 1 != 0 then x := min x cost
        if flags &&& 2 != 0 then y := min y cost
      let label := String.mk ([0,1,2].map (verdict x y))
      buf := buf ++ s!"{names[a]!}{names[b]!} {x} {y} {label}\n"
    IO.print buf

end Replay

def main : IO Unit := Replay.emit
