import Std
namespace Evidence

-- Nonnegative integer weights. Common denominators give exact rational laws.
-- The three bit positions are control, first target and second target.
structure Margins where
  total : Nat
  a : Nat
  b : Nat
  c : Nat
  ab : Nat
  ac : Nat
  bc : Nat
  deriving DecidableEq

structure Joint where
  n000 : Nat
  n001 : Nat
  n010 : Nat
  n011 : Nat
  n100 : Nat
  n101 : Nat
  n110 : Nat
  n111 : Nat

def project (j : Joint) : Margins :=
  ⟨j.n000+j.n001+j.n010+j.n011+j.n100+j.n101+j.n110+j.n111,
   j.n100+j.n101+j.n110+j.n111, j.n010+j.n011+j.n110+j.n111,
   j.n001+j.n011+j.n101+j.n111, j.n110+j.n111, j.n101+j.n111, j.n011+j.n111⟩

def lower (m : Margins) :=
  max (m.ab + m.ac - m.a) (max (m.ab + m.bc - m.b) (m.ac + m.bc - m.c))

def upper (m : Margins) :=
  min m.ab (min m.ac (min m.bc (m.total + m.ab + m.ac + m.bc - (m.a + m.b + m.c))))

-- The explicit last inequality avoids truncated subtraction on invalid margins.
def allowed (m : Margins) (t : Nat) :=
  lower m ≤ t ∧ t ≤ upper m ∧
  m.a + m.b + m.c ≤ m.total + m.ab + m.ac + m.bc

def fill (m : Margins) (t : Nat) : Joint :=
  ⟨m.total + m.ab + m.ac + m.bc - (m.a + m.b + m.c + t),
   m.c + t - (m.ac + m.bc), m.b + t - (m.ab + m.bc), m.bc - t,
   m.a + t - (m.ab + m.ac), m.ac - t, m.ab - t, t⟩

theorem sharp (m : Margins) (t : Nat) :
    (∃ j, project j = m ∧ j.n111 = t) ↔ allowed m t := by
  constructor
  · rintro ⟨j,rfl,rfl⟩
    simp only [allowed, lower, upper, project, Nat.max_le, Nat.le_min]
    omega
  · intro h
    refine ⟨fill m t, ?_, rfl⟩
    cases m
    simp only [allowed, lower, upper, Nat.max_le, Nat.le_min] at h
    simp only [project, fill, Margins.mk.injEq]
    omega

def safe : Joint := ⟨97,0,0,1,0,1,1,0⟩
def unsafeLaw : Joint := ⟨96,1,1,0,1,0,0,1⟩

theorem indistinguishable :
    project safe = project unsafeLaw ∧ lower (project safe) = 0 ∧
    upper (project safe) = 1 ∧ safe.n111 = 0 ∧ unsafeLaw.n111 = 1 := by decide

theorem noPairRule (f : Margins → Bool)
    (correct : ∀ j, f (project j) = true ↔ j.n111 = 0) : False := by
  have ok := (correct safe).mpr rfl
  rw [indistinguishable.1] at ok
  have bad := (correct unsafeLaw).mp ok
  exact absurd bad (by decide)

-- In a 100-ticket model with one bad ticket, even the number of
-- length-n histories with no hits stays positive for every finite n.
theorem zeroHitsPossible (n : Nat) : 0 < 99^n := by
  induction n with
  | zero => decide
  | succ n ih => rw [Nat.pow_succ]; omega

#print axioms sharp
#print axioms indistinguishable
#print axioms noPairRule
#print axioms zeroHitsPossible
end Evidence
