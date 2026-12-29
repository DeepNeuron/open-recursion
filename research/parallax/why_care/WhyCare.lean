import Std

namespace WhyCare

-- true is P. A path is ordered from its earliest source to its reader.
inductive Access where
  | both | keep | erase
open Access

def step (mode : Access) (previous own : Bool) : Bool :=
  match mode with
  | both => previous
  | keep => previous || own
  | erase => previous && own

def chain (m : Access) (root : Bool) (rest : List Bool) :=
  rest.foldl (step m) root

theorem source (a : Bool) (xs : List Bool) : chain both a xs = a := by
  induction xs with
  | nil => rfl
  | cons b xs ih => exact ih

theorem anyKeep (a : Bool) (xs : List Bool) :
    chain keep a xs = (a || xs.any id) := by
  induction xs generalizing a with
  | nil => cases a <;> rfl
  | cons b xs ih =>
    change chain keep (a || b) xs = _
    rw [ih]
    cases a <;> cases b <;> simp

theorem allKeep (a : Bool) (xs : List Bool) :
    chain erase a xs = (a && xs.all id) := by
  induction xs generalizing a with
  | nil => cases a <;> rfl
  | cons b xs ih =>
    change chain erase (a && b) xs = _
    rw [ih]
    cases a <;> cases b <;> simp

theorem sandwich (a : Bool) (xs : List Bool) :
    (chain erase a xs = true → chain both a xs = true) ∧
    (chain both a xs = true → chain keep a xs = true) := by
  rw [source, anyKeep, allKeep]
  cases a <;> simp

theorem mirror (a : Bool) (xs : List Bool) :
    chain erase (!a) (xs.map Bool.not) = !(chain keep a xs) := by
  induction xs generalizing a with
  | nil => rfl
  | cons b xs ih =>
    change chain erase ((!a) && (!b)) (xs.map Bool.not) = !(chain keep (a || b) xs)
    rw [← ih]
    cases a <;> cases b <;> rfl

def count (xs : List Bool) := (xs.filter id).length

theorem paired (xs : List Bool) :
    count xs + count (xs.map Bool.not) = xs.length := by
  induction xs with
  | nil => rfl
  | cons a xs ih =>
    unfold count at *
    cases a <;> simp at * <;> omega

-- Conditional on the path, the 20 balanced starts leave 10, 4, 1, 0
-- all-E assignments at lengths 1, 2, 3, >=4. The shortest length has
-- exactly half the mass. Tails t3 and t4 count lengths >=3 and >=4.
def pVotes (n t3 t4 : Int) :=
  20*n - (10*(n/2) + 4*(n/2-t3) + (t3-t4))

theorem interval (n t3 t4 : Int) (even : n % 2 = 0)
    (h : 0 ≤ t4) (mono : t4 ≤ t3) (a : 6*t3 ≤ n) (b : 24*t4 ≤ n) :
    pVotes n t3 t4 = 13*n + 3*t3 + t4 ∧
    13*n ≤ pVotes n t3 t4 ∧ 96*pVotes n t3 t4 ≤ 65*(20*n) := by
  unfold pVotes
  omega

-- Signed margin of the two actions. An absent message contributes zero.
def sign (x : Bool) : Int := if x then 1 else -1
def msg (x : Option Bool) : Int := x.elim 0 sign
def majority (d : Int) : Int := if 0 < d then 1 else if d < 0 then -1 else 0
def gap (own : Bool) (peer : Option Bool) (d : Int) :=
  sign own + 2*msg peer + 2*majority d

def points (action own : Bool) (peer : Option Bool) (vote : Int) : Int :=
  (if action = own then 1 else 0) + (if peer = some action then 2 else 0) +
  (if vote = sign action then 2 else 0)

theorem augmented (own : Bool) (peer : Option Bool) (d : Int) :
    gap own peer d =
    points true own peer (majority d) - points false own peer (majority d) := by
  have h : majority d = 1 ∨ majority d = -1 ∨ majority d = 0 := by
    unfold majority
    split <;> simp
    omega
  unfold gap
  rcases h with h | h | h <;> rw [h]
  all_goals cases own <;> cases peer with
  | none => decide
  | some p => cases p <;> decide

def decideP (own : Bool) (peer : Option Bool) (d : Int) :=
  decide (gap own peer d > 0)

theorem first (a : Bool) : decideP a none 0 = a := by cases a <;> decide

-- A unanimous prefix has balance ±(k+1). Each next peer is either
-- absent or has exactly the founding sign. The index k increments.
theorem locked (founder own heard : Bool) (k : Nat) :
    decideP own (if heard then some founder else none)
      (sign founder * (↑k + 1)) = founder := by
  cases founder <;> cases own <;> cases heard <;>
    simp [decideP, gap, sign, msg, majority] <;> split <;> omega

def extend (founder : Bool) (k : Nat) : List (Bool × Bool) → List Bool
  | [] => []
  | (own, heard)::xs =>
    decideP own (if heard then some founder else none)
      (sign founder * (↑k + 1)) :: extend founder (k+1) xs

theorem monopoly (founder : Bool) (k : Nat) (xs : List (Bool × Bool)) :
    extend founder k xs = List.replicate xs.length founder := by
  induction xs generalizing k with
  | nil => rfl
  | cons x xs ih =>
    rcases x with ⟨own, heard⟩
    rw [extend, locked, ih, List.length_cons, List.replicate_succ]

-- Exploratory patch pair. First two turn off majority feedback.
-- Site 1 then receives either P or E. Site 5 always receives P.
def fourth (thirdPeer : Bool) :=
  let a := decideP true none 0
  let b := decideP false none 0
  let c := decideP true (some thirdPeer) (sign a + sign b)
  gap false (some a) (sign a + sign b + sign c)

theorem delayed : fourth true = 3 ∧ fourth false = -1 := by decide

theorem noLocal (policy : Bool → Option Bool → Bool) :
    ¬ (policy false (some true) = decide (fourth true > 0) ∧
       policy false (some true) = decide (fourth false > 0)) := by
  rw [delayed.1, delayed.2]
  simp

#print axioms source
#print axioms anyKeep
#print axioms allKeep
#print axioms sandwich
#print axioms mirror
#print axioms paired
#print axioms interval
#print axioms augmented
#print axioms first
#print axioms locked
#print axioms monopoly
#print axioms delayed
#print axioms noLocal
end WhyCare
