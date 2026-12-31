import Std

namespace Replay

/-- Four cases and a reference vertex 4 whose deviation is fixed at zero. -/
def endpoints := #[(0,1),(1,2),(2,3),(3,0),(0,4),(2,4)]

def bit (x i : Nat) := (x >>> i) &&& 1

/-- Project to a ternary archive. The first slot is least significant here. -/
def project (digits : Array Nat) (drop : Nat) : Nat := Id.run do
  let mut code := 0
  for d in digits.reverse do
    let absent := d == 0 || bit drop ((d-1)/2) == 1
    code := 3*code + if absent then 0 else 1 + (d-1)%2
  return code

/-- Merge signed components. Colour one whole component in reverse if
    needed to satisfy the new edge. A contradictory cycle gives no worlds. -/
def solutions (code : Nat) : Nat := Id.run do
  let mut parts := #[1,2,4,8,16]
  let mut colour := 0
  let mut rest := code
  for edge in endpoints do
    let d := rest % 3
    rest := rest / 3
    if d == 0 then continue
    let (i,j) := edge
    let a := parts[i]!
    let b := parts[j]!
    if bit colour i ^^^ bit colour j != d-1 then
      if a == b then return 0
      colour := colour ^^^ b
    for t in [0:5] do
      if bit (a ||| b) t == 1 then parts := parts.set! t (a ||| b)
  if bit colour 4 == 1 then colour := colour ^^^ parts[4]!
  let mut choices := #[colour]
  for i in [0:4] do
    let mask := parts[i]!
    if bit mask 4 == 0 && mask % (1 <<< i) == 0 then
      choices := choices ++ choices.map (fun c => c ^^^ mask)
  return choices.foldl (fun s c => s ||| (1 <<< c)) 0

/-- Support is a 16-bit set of deviations. Membership of zero, fifteen
    and the mismatch log decides three diagnoses. Any other word gives both. -/
def summarize (s : Nat) : String := Id.run do
  let mut lows := 0
  let mut highs := 0
  for i in [0:4] do
    for d in [0:16] do
      if bit s d == 1 then
        if bit d i == 0 then lows := lows ||| (1 <<< i)
        else highs := highs ||| (1 <<< i)
  let mut out := ""
  for m in [0:16] do
    let flat : Nat := 32769
    let diag :=
      (if bit s m == 1 then (if bit flat m == 1 then 1 else 4) else 0) +
      (if (s &&& flat &&& (65535 - (1 <<< m))) != 0 then 2 else 0) +
      (if (s &&& (65535 - (flat ||| (1 <<< m)))) != 0 then 8 else 0)
    let x := 12 ^^^ m
    let no := (lows &&& (15-x)) ||| (highs &&& x)
    let yes := (highs &&& (15-x)) ||| (lows &&& x)
    out := out ++ " " ++ toString (diag + 16*no + 256*yes)
  return out

end Replay

open Replay

def main : IO Unit := do
  let table := (Array.range 729).map solutions
  let mut cache := Array.replicate 65536 ""
  for i in [0:117649] do
    let ds := #[5,4,3,2,1,0].map fun j => i / 7^j % 7
    let mut line := String.join (ds.toList.map toString)
    let mut s := 0
    for tier in [#[0], #[1,2,4], #[3,5,6]] do
      for drop in tier do s := s ||| table[project ds drop]!
      if cache[s]! == "" then cache := cache.set! s (summarize s)
      line := line ++ cache[s]!
    IO.println line
