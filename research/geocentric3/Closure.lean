import Std
namespace Closure

/- Passive site K is known to equal a. The other two sites are X ≤ Y.
   The planned site is Y if atY, otherwise X. F repeats a at both, P
   flips it at both. Only the proposed word (k,x,y) may be admitted. -/

def admitted (a k x y : Bool) : Bool := k == a && (!x || y) && x != y

/-- 0 = F, 1 = P, 2 = no admissible new collision. -/
def report (a k x y atY : Bool) : Nat :=
  if admitted a k x y then
    if (if atY then y else x) == a then 0 else 1
  else 2

theorem new_iff (a k x y : Bool) :
    admitted a k x y = (k == a && !x && y) := by
  cases a <;> cases k <;> cases x <;> cases y <;> decide

def pair (a k x y atY : Bool) (j : Nat) : Bool :=
  (k == a && (!x || y)) &&
  (!(x == a && y == a) && !(x == !a && y == !a)) &&
  (if atY then y else x) == (if j == 0 then a else !a)

theorem report_sound (a k x y atY : Bool) :
    ((report a k x y atY == 0) = pair a k x y atY 0) ∧
    ((report a k x y atY == 1) = pair a k x y atY 1) ∧
    ((report a k x y atY == 2) = !(pair a k x y atY 0 || pair a k x y atY 1)) := by
  cases a <;> cases k <;> cases x <;> cases y <;> cases atY <;> decide

inductive Action | keep | repeatKnown | addOther deriving DecidableEq
open Action

/-- F and P already differ on the planned site. Does the record distinguish
    the proposal from each original, ignoring duplicates and inadmissible words? -/
def works (a k x y atY : Bool) (act : Action) : Bool :=
  let distinct := fun (v : Bool) =>
    (x == v && y == v) || ((if atY then y else x) != v) ||
    (act == addOther && (if atY then x else y) != v) ||
    (act == repeatKnown && k != a)
  !(k == a && (!x || y)) || (distinct a && distinct (!a))

def cost (act : Action) := if act == keep then 0 else 1
def revise (r : Nat) : Action := if r == 2 then keep else addOther

/-- The recommended edit is feasible and every other feasible edit costs more. -/
theorem unique_minimum (a k x y atY : Bool) (other : Action) :
    let best := revise (report a k x y atY)
    works a k x y atY best = true ∧
    (works a k x y atY other = true → other = best ∨ cost best < cost other) := by
  cases a <;> cases k <;> cases x <;> cases y <;> cases atY <;> cases other <;> decide

/-- Misnaming a partner and missing a collision have different action costs. -/
theorem action_equiv (r s : Nat) :
    revise r = revise s ↔ (r = 2 ↔ s = 2) := by
  by_cases hr : r = 2 <;> by_cases hs : s = 2 <;> simp [revise, hr, hs]

theorem twin (a atY : Bool) :
    revise (report a a false true atY) = addOther ∧
    revise (report a (!a) false true atY) = keep := by
  cases a <;> cases atY <;> decide

#print axioms new_iff
#print axioms report_sound
#print axioms unique_minimum
#print axioms action_equiv
#print axioms twin
end Closure
