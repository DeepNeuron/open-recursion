import Transfer
import Timing

/- Compute replay from the signature identities, group coverage and
   endpoint tests. Python constructs truth tables and simulates actions. -/
namespace Replay

def bitMask (n : Nat) (p : Nat → Bool) :=
  (List.range n).foldl (fun acc i => if p i then acc + 2^i else acc) 0

def pivot (s : Nat) := s.testBit 0
def other (s : Nat) := s.testBit 1 != s.testBit 2
def category (s : Nat) :=
  if s == 5 then 3 else if pivot s then 2 else if other s then 1 else 0

def partialRow (n : Nat) : String := Id.run do
  let digit := fun j => n / 3^j % 3
  let known := bitMask 3 fun j => digit j != 0
  let delta := bitMask 3 fun j => digit j == 2
  let pool := bitMask 8 fun s => (s &&& known) == delta
  let classes := bitMask 4 fun t =>
    (List.range 8).any (fun s => pool.testBit s && category s == t)
  return s!"{n} {pool} {classes}"

def partitions : Nat → Nat → List (List Nat)
  | 0, _ => [[]]
  | n+1, size => (List.range (size+1)).flatMap fun k =>
      (partitions n (max size (k+1))).map (k :: ·)

def openBits (labels : List Nat) (m : Nat) : Nat := Id.run do
  let mut remaining := 0
  for block in labels.eraseDups do
    for p in [0:3] do
      if !(List.range 4).any (fun i => labels[i]! == block && m.testBit (3*i+p)) then
        remaining := remaining + 1
  return remaining

end Replay
open Replay

def main : IO Unit := do
  for n in [0:4096] do
    let part := fun i => n / 8^i % 8
    let p := bitMask 4 (fun i => pivot (part i))
    let q := bitMask 4 (fun i => other (part i))
    let f := bitMask 4 (fun i => part i == 5)
    IO.println s!"{n} {p} {q} {f}"
  for i in [0:27] do
    IO.println (partialRow i)
  for labels in partitions 4 0 do
    let code := String.join (labels.map toString)
    for m in [0:4096] do
      let n := 2 ^ openBits labels m
      IO.println s!"{code} {m} {n}"
  for lo in [0:5] do
    for hi in [lo:5] do
      for start in [0:5] do
        for stop in [start:5] do
          let v := if hi < start then 1 else if stop ≤ lo then 0 else 2
          IO.println s!"{lo} {hi} {start} {stop} {v}"
