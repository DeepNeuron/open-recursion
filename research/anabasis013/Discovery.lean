import Std
namespace Revision

abbrev Response := Bool → Bool → Bool → Bool

inductive Atom where
  | reset | a | b | c
  deriving DecidableEq

def atom : Atom → Response
  | .reset => fun _ _ _ => false
  | .a => fun a _ _ => a
  | .b => fun _ b _ => b
  | .c => fun _ _ c => c

-- Canonical calibration. The other placements rename the three slots.
def calibrates (f : Response) : Bool :=
  !f false false false && f true false false && f false true false && !f false false true

theorem oldFails (x : Atom) : calibrates (atom x) = false := by cases x <;> rfl

-- Even arbitrary unary remappings of an old term fail.
theorem unaryFails (x : Atom) (u : Bool → Bool) :
    calibrates (fun a b c => u (atom x a b c)) = false := by
  cases x <;> cases h : u false <;> cases g : u true <;> simp [calibrates,atom,h,g]

structure Table where
  idle : Bool
  right : Bool
  left : Bool
  joint : Bool
  deriving DecidableEq

def apply (t : Table) : Bool → Bool → Bool
  | false, false => t.idle
  | false, true => t.right
  | true, false => t.left
  | true, true => t.joint

def term (t : Table) (x y : Atom) : Response :=
  fun a b c => apply t (atom x a b c) (atom y a b c)

def found (bit : Bool) : Table := ⟨false,true,true,bit⟩

theorem classify (t : Table) (x y : Atom) :
    calibrates (term t x y) = true ↔
      t = found t.joint ∧ ((x = .a ∧ y = .b) ∨ (x = .b ∧ y = .a)) := by
  obtain ⟨i,r,l,j⟩ := t
  cases x <;> cases y <;> cases i <;> cases r <;> cases l <;> cases j <;> decide

theorem twoFits (b : Bool) : calibrates (term (found b) .a .b) = true := rfl

theorem oneProbe (t : Table) (x y : Atom) (ok : calibrates (term t x y) = true) :
    t = found (term t x y true true false) := by
  obtain ⟨h, pair⟩ := (classify t x y).mp ok
  rcases pair with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ <;> exact h

theorem minimal (a b c : Bool) :
    term (found false) .a .b a b c ≠ term (found true) .a .b a b c ↔
      a = true ∧ b = true := by
  cases a <;> cases b <;> cases c <;> decide

-- No estimator seeing just the diagnostic record can always choose correctly.
def diagnostic (f : Response) :=
  [f false false false, f true false false, f false true false, f false false true]

theorem noEarlyChoice (guess : List Bool → Bool) :
    ¬ ∀ j, guess (diagnostic (term (found j) .a .b)) = j := by
  intro h
  exact Bool.false_ne_true ((h false).symm.trans (h true))

theorem saturation (x y : Bool) : apply (found true) x y = (x || y) := by
  cases x <;> cases y <;> rfl

theorem cancellation (x y : Bool) : apply (found false) x y = (x != y) := by
  cases x <;> cases y <;> rfl

theorem associative (j x y z : Bool) :
    apply (found j) (apply (found j) x y) z =
      apply (found j) x (apply (found j) y z) := by
  cases j <;> cases x <;> cases y <;> cases z <;> rfl

-- An alternative response agrees with every clamp of size at most two.
def lift3 (j : Bool) : Response := fun x y z =>
  apply (found j) (apply (found j) x y) z

def rival (j : Bool) : Response := fun x y z =>
  if x && y && z then !lift3 j x y z else lift3 j x y z

theorem arityBoundary (j x y z : Bool) :
    lift3 j x y z ≠ rival j x y z ↔ x = true ∧ y = true ∧ z = true := by
  cases j <;> cases x <;> cases y <;> cases z <;> decide

end Revision
