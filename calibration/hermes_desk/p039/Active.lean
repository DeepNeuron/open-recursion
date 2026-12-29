import Std

namespace Active

-- Keys give the target slot of each source bit, indexed from zero.
abbrev Key := List Nat
def keys : List Key := [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]]
def tests := List.range 9

structure Bank where
  states : List Nat
  menu : List Nat
  flips : Nat
  deriving Inhabited

-- Three-bit words in printed order. These constants are independent
-- of the Python table. A test compares state zero with 1, 2 or 3.
def banks : List Bank := [
  ⟨[0,4,2,1,1,4,6,7], [0,4,8,1,5,6,2,3,7], 5⟩,
  ⟨[7,1,4,2,6,5,3,7], [7,0,5,3,8,1,4,6,2], 2⟩,
  ⟨[5,7,3,4,3,2,7,4], [3,8,4,2,0,7,6,1,5], 6⟩]

def source (b : Bank) (s i : Nat) := b.states[s]!.testBit (2-i)
def target (b : Bank) (k : Key) (s j : Nat) :=
  xor (source b s (k.idxOf j)) (b.flips.testBit (2-j))

def bit (b : Bank) (k : Key) (d : Nat) :=
  let q := b.menu[d]!
  target b k 0 (q%3) != target b k (1+q/3) (q%3)

def held (b : Bank) (k guess : Key) : Nat :=
  let pairs : List (Nat × Nat) := [(4,5),(4,6),(4,7),(5,6),(5,7),(6,7)]
  (pairs.map fun (u,v) => [0,1,2].countP fun i =>
    (source b u i != source b v i) ==
      (target b k u guess[i]! != target b k v guess[i]!)).sum

theorem transfer : banks.all (fun b => keys.all fun k => keys.all fun guess =>
    (held b k guess == 18) == (k == guess)) = true := by native_decide

def singletons (signature : Key → List Bool) :=
  let codes := keys.map signature
  codes.countP fun code => codes.count code == 1

def fixed (b : Bank) (ds : List Nat) :=
  singletons fun k => ds.map (bit b k)

def triples := tests.flatMap fun x => tests.flatMap fun y =>
  (tests.filter fun z => decide (x < y) && decide (y < z)).map fun z => [x,y,z]

-- The 84 unordered triples cover sampling without replacement.
-- Reordering a fixed set cannot change which keys share a response.
theorem staticBound : banks.all (fun b =>
    let scores := triples.map (fixed b)
    scores.length == 84 && scores.contains 4 && scores.all (fun n => decide (n ≤ 4)) &&
    triples.any (fun ds => tests.any (fun d => fixed b (d::ds) == 6))) = true := by
  native_decide

-- Complementary signatures in the third bank induce duplicate partitions.
theorem uniformTotals : (banks.map fun b =>
    (triples.map (fixed b)).sum) = [312,312,234] := by native_decide

-- Exhaust every adaptive two-step tree, allowing even repeated tests.
-- No single test determines a key. Three early singletons would
-- leave three other keys sharing a single two-bit history.
def early (b : Bank) (x y z : Nat) :=
  singletons fun k =>
    let a := bit b k x
    [a, bit b k (if a then z else y)]

theorem earlyBound : banks.all (fun b => tests.all fun x =>
    fixed b [x] == 0 && tests.all fun y => tests.all fun z =>
      decide (early b x y z ≤ 3)) = true := by native_decide

-- In a perfect depth-three tree each nonsingleton at depth two has
-- room for at most two worlds. There are at most four histories.
theorem costBound (singles groups : Nat)
    (slots : singles + groups ≤ 4) (capacity : 6 ≤ singles + 2*groups) :
    16 ≤ 2*singles + 3*(6-singles) := by omega

inductive Tree where
  | empty
  | answer (key : Key)
  | probe (d : Nat) (zero one : Tree)

-- One action for the entire live set. No branch may depend on a
-- hidden key except through an earlier test result.
def part (b : Bank) (live : List Key) (d : Nat) (v : Bool) :=
  live.filter fun k => bit b k d == v

def legal (b : Bank) (live : List Key) (used : List Nat) : Tree → Bool
  | .empty => live.isEmpty
  | .answer k => keys.contains k && !live.isEmpty &&
      (live.length == 1 || used.length == 3)
  | .probe d l r => decide (live.length > 1) && decide (used.length < 3) &&
      tests.contains d && !used.contains d &&
      legal b (part b live d false) (d::used) l &&
      legal b (part b live d true) (d::used) r

structure Result where
  live : List Key
  guess : Key
  cost : Nat
  idle : Nat

def run (b : Bank) (k : Key) (live : List Key) (cost idle : Nat) : Tree → Result
  | .empty => ⟨[],[],cost,idle⟩
  | .answer g => ⟨live,g,cost,idle⟩
  | .probe d l r =>
    let a := bit b k d
    let xs := part b live d a
    let waste := idle + if xs == live then 1 else 0
    if a then run b k xs (cost+1) waste r else run b k xs (cost+1) waste l

def metrics (b : Bank) (t : Tree) : List Nat :=
  let rows := keys.map fun k =>
    let s := run b k keys 0 0 t
    let n := held b k s.guess
    [s.live.length == 1, s.guess == k, !(s.live.contains s.guess),
      n == 18, s.live.length == 1 && s.guess == k].map (fun v => if v then 1 else 0) ++ [s.cost,s.idle,n]
  (List.range 8).map fun i => (rows.map fun row => row[i]!).sum

-- Bank-major order, then the six roles. Each row is independently
-- recomputed from all six possible wirings.
def verify (ts : List Tree) (expected : List (List Nat)) : Bool :=
  ts.length == 18 && expected.length == 18 &&
    (ts.zip expected).zipIdx.all fun ((t, want), i) =>
      let b := banks[i / 6]!
      legal b keys [] t && metrics b t == want

def invariantAnswers (x y : List Tree) : Bool :=
  (x.zip y).zipIdx.all fun ((t,u),i) =>
    let b := banks[i / 6]!
    let g := (run b keys[0]! keys 0 0 t).guess
    keys.all fun k => (run b k keys 0 0 t).guess == g && (run b k keys 0 0 u).guess == g

def identified (rows : List (List Nat)) := (rows.map fun row => row[0]!).sum

def optimal (ts : List Tree) : Bool :=
  ts.length == 3 && (banks.zip ts).all fun (b,t) =>
    legal b keys [] t && metrics b t == [6,6,0,6,6,16,0,108]

end Active
