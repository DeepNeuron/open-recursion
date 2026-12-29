import Init

namespace Loops

abbrev Triple := Bool × Bool × Bool
def left (a : Bool) (x : Triple) : Triple :=
  (x.2.1 ^^ a, x.1 ^^ a, x.2.2)
def right (b : Bool) (x : Triple) : Triple :=
  (x.1, x.2.2 ^^ b, x.2.1 ^^ b)
def edge (c : Bool) (x : Triple) : Triple :=
  (x.2.2 ^^ c, x.2.1, x.1 ^^ c)

theorem conjugate (a b : Bool) (x : Triple) :
    left a (right b (left a x)) = edge (a ^^ b) x := by
  rcases x with ⟨i,j,k⟩
  cases a <;> cases b <;> cases i <;> cases j <;> cases k <;> rfl

theorem closed (c : Bool) (x : Triple) :
    edge (!c) (edge c x) = (!x.1, x.2.1, !x.2.2) := by
  rcases x with ⟨i,j,k⟩
  cases c <;> cases i <;> cases j <;> cases k <;> rfl

theorem action (x : Triple) :
    (edge false x = x ∧ edge true x = (!x.1,x.2.1,!x.2.2)) ∨
    (edge true x = x ∧ edge false x = (!x.1,x.2.1,!x.2.2)) := by
  rcases x with ⟨i,j,k⟩
  cases i <;> cases j <;> cases k <;> decide +kernel

theorem flat (i j k : Bool) :
    ((i ^^ j) ^^ (j ^^ k)) = (i ^^ k) := by
  cases i <;> cases j <;> cases k <;> rfl

end Loops
#print axioms Loops.conjugate
#print axioms Loops.closed
#print axioms Loops.action
#print axioms Loops.flat
