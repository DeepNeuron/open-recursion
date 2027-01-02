import Init

namespace Reference
-- Priority ranks of A, B, C and D. A smaller rank wins a request.
structure Order where
  a : Nat
  b : Nat
  c : Nat
  d : Nat
  deriving DecidableEq

def orders : List Order :=
  (List.range 4).flatMap fun a =>
  (List.range 4).flatMap fun b =>
  (List.range 4).flatMap fun c =>
  (List.range 4).flatMap fun d =>
  if a != b && a != c && a != d && b != c && b != d && c != d
  then [⟨a,b,c,d⟩] else []

theorem count : orders.length = 24 := by decide

-- Questions AB AC BC AD CD BD. True means the first source won.
def answers (x : Order) : List Bool :=
  [decide (x.a < x.b), decide (x.a < x.c), decide (x.b < x.c),
   decide (x.a < x.d), decide (x.c < x.d), decide (x.b < x.d)]

-- Which buffered comparison can be inferred from two already observed?
-- The indices naming records start at 1.
def save (history : List Bool) : Nat :=
  match history with
  | [_] => 1
  | [ab,_,bc] => if ab == bc then 3 else 2
  | [ab,ac,bc,_] => if ab == bc || ab != ac then 4 else 3
  | [ab,ac,bc,_,cd] =>
      if ab == bc || ab != ac || ac == cd then 5 else 4
  | [ab,ac,bc,ad,cd,bd] =>
      if ab == bc || ab != ac || ac == cd || ac != ad || bc != bd then 6 else 5
  | _ => 0

def times := [1,3,4,5,6]
def archive (x : Order) := times.map fun t => save ((answers x).take t)

def legal (ids : List Nat) : Bool :=
  ids.length == times.length && ids.eraseDups.length == ids.length &&
    (times.zip ids).all (fun p => p.2 ≤ p.1 && p.1 ≤ p.2 + 1)

-- The independent reader never asks what the writer would have done
-- in a rival world. It checks only the original answers in this archive.
def consistent (ids : List Nat) (x y : Order) : Bool :=
  ids.all (fun i => (answers x)[i-1]? == (answers y)[i-1]?)

theorem fiveLegal : orders.all (fun x => legal (archive x)) = true := by decide

set_option maxHeartbeats 2000000 in
theorem fiveSufficient :
    orders.all (fun x => orders.all (fun y =>
      !consistent (archive x) x y || x == y)) = true := by decide

-- With the payload identities visible, the untouched schedule has to
-- keep each original at its own time. Every omitted pair has a twin.
def allIds := [1,2,3,4,5,6]
set_option maxHeartbeats 2000000 in
theorem fixedNeedsSix :
    allIds.all (fun i => orders.any (fun x => orders.any (fun y =>
      x != y && consistent (allIds.erase i) x y))) = true := by decide

#print axioms count
#print axioms fiveLegal
#print axioms fiveSufficient
#print axioms fixedNeedsSix
end Reference
