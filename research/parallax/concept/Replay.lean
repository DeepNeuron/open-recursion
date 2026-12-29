import Matched

namespace Replay
open Birth

-- Generate ordered partitions as lists of nonempty blocks of case indices.
def insertCase (i : Nat) : List (List Nat) → List (List (List Nat))
  | [] => [[[i]]]
  | g::rest => ((i::g)::rest) :: (insertCase i rest).map (g :: ·)

def partitions := [1,2,3].foldl (fun ps i => ps.flatMap (insertCase i)) [[[0]]]

def shared (ms : Array Nat) (g : List Nat) :=
  g.foldl (fun acc i => acc &&& ms[i]!) 7 != 0

def colors (p : Nat) (g : List Nat) : List Nat × List Nat :=
  g.partition fun i => p.testBit i

-- Compare the partition as given, and as an inherited vocabulary
-- augmented by the protected answer. Empty subgroups pass vacuously.
def test (ms : Array Nat) (p : Nat) (g : List Nat) : Bool × Bool :=
  let (a,b) := colors p g
  let joined := shared ms a && shared ms b
  ((a.isEmpty || b.isEmpty) && joined, joined)

-- Any coarsest representation must merge each pair that can share
-- an answer. Look for a failure of transitivity or of joint fit.
def failure (ms : Array Nat) (p : Nat) : Nat := Id.run do
  let is := [0,1,2,3]
  let edge := fun i j => p.testBit i == p.testBit j && ms[i]! &&& ms[j]! != 0
  let classes := (is.map fun i => is.filter (edge i)).toArray
  for i in is do
    if classes[i]!.any (fun j => classes[i]! != classes[j]!) then return 1
  if classes.all (shared ms) then return 0 else return 2

def profile (ms : Array Nat) (p : Nat) : List Nat := Id.run do
  let mut valid := 0
  let mut old := 0
  let mut n := 0
  let mut k := 5
  let mut bit := 1
  for blocks in partitions do
    let results := blocks.map (test ms p)
    if results.all Prod.snd then old := old + bit
    if results.all Prod.fst then
      valid := valid + bit
      if blocks.length < k then
        k := blocks.length
        n := 0
      if blocks.length == k then n := n + 1
    bit := bit * 2
  return [valid,old,k,n,failure ms p]

def emit (xs : List Nat) : IO Unit :=
  IO.println (String.intercalate " " (xs.map toString))

def replay : IO Unit := do
  emit [score routine (fun _ => false),score stress (fun _ => false),allCases.length]
  for keep in [true,false] do
    for fresh in [false,true] do
      let a := Arm.mk fresh keep
      emit [score routine (Prod.snd ∘ view a),score stress (Prod.snd ∘ view a),fidelity a]
  for a in [1:8] do
    for b in [1:8] do
      for c in [1:8] do
        for d in [1:8] do
          for p in [0:8] do
            emit ([a,b,c,d,p] ++ profile #[a,b,c,d] p)

end Replay

def main : IO Unit := Replay.replay
