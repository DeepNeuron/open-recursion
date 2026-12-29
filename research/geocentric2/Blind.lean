import Std
namespace Blind

/- Name the known site A and the two remaining sites X,Y in local order.
   The passive bit a is arbitrary. F repeats a, P flips both unseen bits. -/
inductive Site | known | x | y deriving DecidableEq, Repr
open Site

def read (a u v : Bool) : Site → Bool
  | known => a
  | x => u
  | y => v

def allowed (wide u v : Bool) : Bool := u == v || (wide && !u && v)

def separates (a wide : Bool) (plan : List Site) : Bool :=
  [false,true].all fun u => [false,true].all fun v =>
  [false,true].all fun s => [false,true].all fun t =>
    !(allowed wide u v && allowed wide s t) || (u == s && v == t) ||
    plan.any (fun b => read a u v b != read a s t b)

def useful (a : Bool) (b : Site) : Bool := read a a a b != read a (!a) (!a) b

theorem no_probe (a : Bool) : separates a false [] = false := by
  cases a <;> decide

theorem optimal (a : Bool) (b : Site) :
    useful a b = (b != known) ∧ separates a false [b] = useful a b ∧
    separates a true [b] = false := by
  cases a <;> cases b <;> decide

theorem missing (u v : Bool) :
    (allowed true u v && !allowed false u v) = (!u && v) := by
  cases u <;> cases v <;> decide

/-- The omitted law (false,true) collides with F exactly when
    the planned bit equals the known bit. Otherwise it collides with P. -/
theorem collision (a : Bool) (b : Site) (h : useful a b = true) :
    (read a false true b = read a a a b ↔ (b == y) = a) ∧
    (read a false true b = read a (!a) (!a) b ↔ (b == y) ≠ a) := by
  cases a <;> cases b <;> revert h <;> decide

theorem repair (a : Bool) (b c : Site) :
    separates a true [b,c] = ((b == x && c == y) || (b == y && c == x)) := by
  cases a <;> cases b <;> cases c <;> decide

/-- A plan and a world can have identical exact records in both families.
    Observations alone cannot tell which admissibility rule is in force. -/
theorem common_record (a : Bool) (plan : List Site) :
    ∃ u v, allowed true u v = true ∧ allowed false u v = true ∧
    plan.map (read a u v) = plan.map (fun _ => a) := by
  refine ⟨a,a,by cases a <;> decide, by cases a <;> decide, ?_⟩
  have same : read a a a = fun _ => a := by funext b; cases b <;> rfl
  rw [same]

#print axioms no_probe
#print axioms optimal
#print axioms missing
#print axioms collision
#print axioms repair
#print axioms common_record
end Blind
