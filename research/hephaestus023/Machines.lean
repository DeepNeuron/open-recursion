import Init

namespace Invention
inductive Key where | A | B
open Key
abbrev Word := List Key
abbrev Controls := Key → List Nat

def seed0 : Controls
  | A => [1,8,3,2,7,4,5,0,6,9,10,11]
  | B => [4,2,6,7,0,3,5,1,8,9,10,11]

def seed2 : Controls
  | A => [6,0,3,4,2,7,5,1,8,9,10,11]
  | B => [1,5,8,4,7,2,0,6,3,9,10,11]

def labels := [0,0,0,1,1,1,2,2,2,0,1,2]

-- Row-major pair codes. Replay the actual state transitions left to right.
def pairs (m : Controls) (w : Word) : List Nat :=
  (List.range 12).map fun s =>
    let t := w.foldl (fun k a => (m a).getD k 12) s
    3 * labels.getD s 3 + labels.getD t 3

def common (m : Controls) (suite : List Word) : List Nat :=
  suite.foldl (fun xs w =>
    let ps := pairs m w
    xs.filter (fun x => ps.contains x)) (List.range 9)

theorem primitives :
    common seed0 [[A],[B]] = List.range 9 ∧
    common seed2 [[A],[B]] = List.range 9 := by decide

theorem primary : common seed0 [[B,B,B,B,B,B]] = [0,4,8] := by decide

theorem partialSuite :
    common seed2 [[A,A],[A,B],[B,A]] = [0,4,8] ∧
    common seed2 [[B,B,B,B,B,B,B,B,B]] = [0,4,8] := by decide

-- A nonidentity permutation of [0,1,2] keeps both marginal laws uniform.
def escapes (w : Word) (i j k : Nat) : Bool :=
  let ps := pairs seed2 w
  [0,1,2].all (fun n => [i,j,k].contains n) && [i,j,k] != [0,1,2] &&
    ps.contains i && ps.contains (3+j) && ps.contains (6+k)

theorem uniformDrift :
    escapes [A,A] 1 0 2 ∧ escapes [A,B] 0 2 1 ∧ escapes [B,A] 2 0 1 := by
  decide

-- Extend the first word or begin a new one. This generates every ordered
-- suite of nonempty words of exactly the given total cost.
def suites : Nat → List (List Word)
  | 0 => [[]]
  | n+1 => (suites n).flatMap fun tail =>
    [A,B].flatMap fun a =>
      match tail with
      | [] => [[[a]]]
      | w :: ws => [[a] :: tail, (a :: w) :: ws]

def cheaperFail (m : Controls) : Bool :=
  (List.range 6).all fun n =>
    (suites n).all fun ws => (common m ws).any fun p => p != 0 && p != 4 && p != 8

set_option maxRecDepth 8192
set_option maxHeartbeats 3000000 in
theorem primaryLower : cheaperFail seed0 = true := by decide

set_option maxHeartbeats 3000000 in
theorem partialLower : cheaperFail seed2 = true := by decide

#print axioms primitives
#print axioms primary
#print axioms partialSuite
#print axioms uniformDrift
#print axioms primaryLower
#print axioms partialLower
end Invention
