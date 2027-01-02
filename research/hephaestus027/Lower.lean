import Online

namespace Reference

-- Rename the last asked pair B,D and name the other two A,C.
-- These priorities put the last pair in the middle in opposite orders.
def left : Order := ⟨0,1,3,2⟩
def right : Order := ⟨0,2,3,1⟩

theorem samePast : left ≠ right ∧ consistent [1,2,3,4,5] left right ∧
    !consistent [6] left right := by decide

def verifies (ids : List Nat) (x : Order) : Bool :=
  orders.all (fun y => !consistent ids x y || x == y)

-- Unordered subsets suffice because the verifier can use only labeled records.
def subsets : List Nat → List (List Nat)
  | [] => [[]]
  | i :: is => let ss := subsets is; ss ++ ss.map (i :: ·)

-- The two worlds have the very same write prefix. The last comparison
-- itself is compulsory to distinguish them, leaving at most three earlier
-- records. No such set works, even without a retention limit.
theorem fourImpossible :
    (subsets [1,2,3,4,5]).all (fun earlier =>
      earlier.length > 3 || !(verifies (6 :: earlier) left &&
                            verifies (6 :: earlier) right)) = true := by decide

-- A different timing example. The requests are AB AC AD BC BD CD.
-- Map this order back to the record IDs defined in Online.
def requests := [1,2,4,3,6,5]
def plans (x : Order) : List (List Nat) :=
  [1,2,4].flatMap fun first => [2,4,3,6].flatMap fun second =>
    [4,3,6,5].filterMap fun third =>
      let ids := [first,second,third]
      if ids.eraseDups.length == 3 && verifies ids x then some ids else none

set_option maxHeartbeats 4000000 in
theorem hindsight : orders.all (fun x => !(plans x).isEmpty) = true := by decide

-- By time 3 A has won three times. The first write must preserve AB
-- for ABCD, and AC for ACBD. The two choices cannot be reconciled.
def abc : Order := ⟨0,1,2,3⟩
def acb : Order := ⟨0,2,1,3⟩
theorem conflict :
    consistent (requests.take 3) abc acb ∧
    (plans abc).all (fun p => p.head? == some 1) ∧
    (plans acb).all (fun p => p.head? == some 2) := by decide

#print axioms samePast
#print axioms fourImpossible
#print axioms hindsight
#print axioms conflict
end Reference
