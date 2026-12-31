import Std

namespace Tapes

inductive Move where
  | left | right | both
  deriving DecidableEq

structure Table where
  soloLeft : Bool
  soloRight : Bool
  consume : Move
  emit : Bool
  deriving DecidableEq

-- Semantics on lengths of unary tapes. The table sees only empty/nonempty.
def run (t : Table) : Nat → Nat → Nat
  | 0, b => if t.soloRight then b else 0
  | a+1, 0 => if t.soloLeft then a+1 else 0
  | a+1, b+1 =>
    t.emit.toNat + match t.consume with
    | .left => run t a (b+1)
    | .right => run t (a+1) b
    | .both => run t a b
termination_by a b => a + b

def cancel : Table := ⟨true, true, .both, false⟩

theorem two (t : Table) (h : run t 1 3 = 2 ∧ run t 3 1 = 2) : t = cancel := by
  revert h
  rcases t with ⟨l,r,m,e⟩
  cases l <;> cases r <;> cases m <;> cases e <;> simp [run, cancel, Bool.toNat]

theorem remainder (l r : Bool) (a b : Nat) :
    run ⟨l,r,.both,false⟩ a b =
    (if l then a-b else 0) + (if r then b-a else 0) := by
  induction a generalizing b with
  | zero => simp [run]
  | succ a ih =>
    cases b with
    | zero => simp [run]
    | succ b => simp only [run, ih]; simp [ih]

theorem all_trips (a b : Nat) : run cancel a b = a-b + (b-a) := by
  simp [cancel, remainder]

/-- Whichever tape ends first, its solo action can be changed invisibly. -/
theorem one_insufficient (a b : Nat) :
    ∃ t, run t a b = run cancel a b ∧ ∃ x y, run t x y ≠ run cancel x y := by
  by_cases h : a ≤ b
  · refine ⟨⟨false,true,.both,false⟩, ?_, 1, 0, by simp [cancel, run]⟩
    simp [cancel, remainder, Nat.sub_eq_zero_of_le h]
  · refine ⟨⟨true,false,.both,false⟩, ?_, 0, 1, by simp [cancel, run]⟩
    simp [cancel, remainder, Nat.sub_eq_zero_of_le (Nat.le_of_not_ge h)]

end Tapes

namespace Extrapolation

/-- The higher-degree rival vanishes on every tested dial, even with repeats. -/
def bump : List Int → Int → Int
  | [], _ => 1
  | a :: rest, x => (x-a)*(x-a)*bump rest x

theorem bump_zero (xs : List Int) (x : Int) : bump xs x = 0 ↔ x ∈ xs := by
  induction xs with
  | nil => simp [bump]
  | cons a as ih => simp [bump, Int.mul_eq_zero, Int.sub_eq_zero, ih]

theorem rival (f : Int → Int) (xs : List Int) (u : Int) (fresh : u ∉ xs) :
    (∀ x ∈ xs, f x + bump xs x = f x) ∧ f u + bump xs u ≠ f u := by
  constructor
  · intro x hx
    rw [(bump_zero xs x).mpr hx, Int.add_zero]
  · have h := mt (bump_zero xs u).mp fresh
    omega

end Extrapolation
