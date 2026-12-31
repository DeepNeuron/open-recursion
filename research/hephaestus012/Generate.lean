import Std

namespace Generate

-- A bit at position x represents the response to four-bit input x.
-- These operations evaluate all 16 inputs in parallel.
def invert (x : Nat) := 65535 ^^^ x

def gate (g a b : Nat) :=
  (if g.testBit 0 then invert a &&& invert b else 0) |||
  (if g.testBit 1 then invert a &&& b else 0) |||
  (if g.testBit 2 then a &&& invert b else 0) |||
  (if g.testBit 3 then a &&& b else 0)

structure Recipe where
  start : Nat
  same : Nat
  diff : Nat
  deriving DecidableEq

def recipes :=
  [0,1].flatMap fun b => (List.range 16).flatMap fun g =>
    (List.range 16).map fun h => Recipe.mk b g h

def singles := [1,2,4,8]
def pairs := [3,5,6,9,10,12]
def reserved := [7,11,13,14,15]
def training := singles ++ pairs

def columns : List (Nat × Nat) := [(1,43690),(2,52428),(4,61680),(8,65280)]

def goal (m : Nat) := columns.foldl (fun state w =>
  if m &&& w.1 == 0 then state else state ^^^ w.2) 0

-- The only reads of the calibration table are at zero and unit inputs.
def build (r : Recipe) (table : Nat) :=
  let base := table.testBit 0
  let out := columns.foldl (fun state w =>
    gate (if table.testBit w.1 == base then r.same else r.diff) state w.2)
    (65535 * r.start)
  if out.testBit 0 == base then out else invert out

def exactOn (tasks : List Nat) (r : Recipe) :=
  tasks.all fun m => build r (goal m) == goal m

def different (x y : Nat) := x != y && x != invert y

def newOn (r : Recipe) := reserved.all fun m =>
  training.all fun t => different (build r (goal m)) (goal t)

set_option maxRecDepth 4096
set_option maxHeartbeats 5000000

-- Find the best recipes on the selection tasks alone. A perfect recipe
-- wins since each selected task has positive mass and all pay the same fee.
def best := recipes.filter (exactOn training)

theorem search : recipes.length = 512 ∧ best =
    [⟨0,3,6⟩, ⟨0,3,9⟩, ⟨0,12,6⟩, ⟨0,12,9⟩,
     ⟨1,3,6⟩, ⟨1,3,9⟩, ⟨1,12,6⟩, ⟨1,12,9⟩] := by decide +kernel

-- Reuse the exact winner list instead of running search a second time.
theorem transfer : best.all (exactOn reserved) = true ∧ best.all newOn = true := by
  rw [search.2]
  decide +kernel

-- Any single raw wire agrees at exactly eight inputs on every pair task,
-- including if the sensor polarity is reversed.
def agreements (a b : Nat) :=
  ((List.range 16).filter fun x => a.testBit x == b.testBit x).length

theorem obsolete : singles.all (fun s => pairs.all (fun p =>
    agreements (goal s) (goal p) == 8)) = true := by decide +kernel

-- Equal calibration does not fix the rest of a general truth table.
def observe (table : Nat) := (0 :: singles).map (fun x => table.testBit x)

theorem ambiguity : observe (goal 3) = observe 39054 ∧
    agreements (goal 3) 39054 = 5 ∧
    best.all (fun r => build r 39054 == goal 3) = true := by
  rw [search.2]
  decide +kernel

-- Fixed pair of possible losses. Change only the priority.
theorem conflict : (goal 3).testBit 2 ≠ (goal 5).testBit 2 ∧
    agreements (goal 3) (goal 5) = 8 ∧
    best.all (fun r => different (build r (goal 3)) (build r (goal 5))) = true := by
  rw [search.2]
  decide +kernel

-- Count old and shifted generations. Optimal fixed fitness is 32 or
-- 28 respectively. A perfect constructor scores 30 in both.
theorem boundary (old shifted : Nat) :
    (30*(old+shifted) > 32*old + 28*shifted ↔ old < shifted) ∧
    (30*(old+shifted) = 32*old + 28*shifted ↔ old = shifted) := by omega

theorem selection (x y : Nat) (hx : 0 < x) (hy : 0 < y) :
    (x*30)*y > x*(y*29) := by
  rw [Nat.mul_assoc, Nat.mul_comm 30 y]
  exact Nat.mul_lt_mul_of_pos_left (Nat.mul_lt_mul_of_pos_left (by decide) hy) hx

-- Exploratory priority test. The late observer receives both its one
-- stored bit and the identity of the goal before choosing its answer.
-- Any deterministic pair of decoders is a table with two output pairs.
abbrev Answers := Bool × Bool

def credit (x : Nat) (a : Answers) : Nat :=
  (if a.1 == (goal 3).testBit x then 1 else 0) +
  (if a.2 == (goal 5).testBit x then 1 else 0)

def late (q : Nat → Bool) (lo hi : Answers) (xs : List Nat) :=
  (xs.map fun x => credit x (if q x then hi else lo)).sum

def bestLate (lo hi : Answers) (xs : List Nat) :=
  (xs.map fun x => max (credit x lo) (credit x hi)).sum

theorem late_bound (q : Nat → Bool) (lo hi : Answers) :
    late q lo hi (List.range 16) ≤ 24 := by
  have bound (xs : List Nat) : late q lo hi xs ≤ bestLate lo hi xs := by
    induction xs with
    | nil => simp [late, bestLate]
    | cons x xs ih =>
      simp only [late, bestLate, List.map_cons, List.sum_cons] at *
      split <;> omega
  apply Nat.le_trans (bound _)
  rcases lo with ⟨a,b⟩
  rcases hi with ⟨c,d⟩
  cases a <;> cases b <;> cases c <;> cases d <;> decide +kernel

theorem late_exact :
    late (fun x => (goal 3).testBit x) (false,false) (true,true) (List.range 16) = 24 := by
  decide +kernel

end Generate

#print axioms Generate.search
#print axioms Generate.transfer
#print axioms Generate.obsolete
#print axioms Generate.ambiguity
#print axioms Generate.conflict
#print axioms Generate.boundary
#print axioms Generate.selection
#print axioms Generate.late_bound
#print axioms Generate.late_exact
