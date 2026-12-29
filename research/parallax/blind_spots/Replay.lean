import Std

/- Independent algorithm. Count uncovered cases by class, then test
   candidate instruments by refining the original partition directly. -/
namespace Replay
def pop (x : Nat) := x % 2 + x / 2 % 2 + x / 4 % 2

def misses (ms : List Nat) (k : Nat) : Nat := Id.run do
  let mut best := ms.length
  for mask in [1:8] do
    if pop mask ≤ k then
      best := min best (ms.countP fun m => m &&& mask == 0)
  return best

def partitions : List (List Nat) := Id.run do
  let mut ps := []
  for b in [0:2] do
    for c in [0:b+2] do
      for d in [0:(max b c)+2] do ps := [0,b,c,d] :: ps
  return ps.reverse

def grouped (indices ms : List Nat) :=
  let pairs := indices.zip ms
  indices.eraseDups.map fun i => (pairs.filter fun p => p.1 == i).map Prod.snd

def capacity (ms : List Nat) (p : List Nat) : List Nat :=
  let gs := grouped p ms
  let es := [1,2,3].map fun k => (gs.map fun g => misses g k).sum
  es ++ [0,1].map fun t => 1 + es.findIdx (· ≤ t)

def cuts (lib : Nat) := (List.range 7).filter (fun i => lib.testBit i) |>.map (· + 1)

def partitionBy (qs : List Nat) : List Nat :=
  (List.range 4).map fun i =>
    qs.foldl (fun n q => 2*n + (if q.testBit i then 1 else 0)) 0

def works (ms p : List Nat) :=
  (grouped p ms).all fun g => g.foldl (· &&& ·) 7 != 0

def partitionIds := (List.range 128).map fun lib =>
  let p := partitionBy (cuts lib)
  let labels := p.eraseDups
  partitions.idxOf (p.map labels.idxOf)

def costs (fs : Array Bool) (ids sizes : Array Nat) : Array Nat := Id.run do
  let mut out := #[]
  for lib in [0:128] do
    let mut best := if fs[ids[lib]!]! then sizes[lib]! else 8
    for i in [0:7] do
      if lib.testBit i then best := min best out[lib - 2^i]!
    out := out.push best
  return out

def pairMiss (ms : List Nat) :=
  ms.foldl (· &&& ·) 7 == 0 && ms.all fun a => ms.all fun b => a &&& b != 0

def replay : IO Unit := do
  let ids := partitionIds.toArray
  let sizes := ((List.range 128).map fun i => (cuts i).length).toArray
  for a in [1:8] do
    for b in [1:8] do
      for c in [1:8] do
        for d in [1:8] do
          let ms := [a,b,c,d]
          let cells := partitions.flatMap (capacity ms)
          let qs := costs (partitions.map (works ms)).toArray ids sizes
          let row := ms ++ cells ++ [if pairMiss ms then 1 else 0] ++ qs.toList
          IO.println (String.join (row.map toString))
end Replay

def main : IO Unit := Replay.replay
