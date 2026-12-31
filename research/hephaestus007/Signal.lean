import Evidence
namespace Signal
open Evidence

-- Denominator 1000*s. The singleton cells are forced to have exactly
-- the same mass as the forbidden triple. No independence within a shot.
def margins (s : Nat) : Margins :=
  ⟨1000*s,20*s,20*s,20*s,10*s,10*s,10*s⟩

theorem law {s : Nat} (j : Joint) (h : project j = margins s) :
    j.n001 = j.n111 ∧ j.n010 = j.n111 ∧ j.n100 = j.n111 ∧
    j.n000 + j.n111 = 970*s ∧ j.n011 + j.n111 = 10*s ∧
    j.n101 + j.n111 = 10*s ∧ j.n110 + j.n111 = 10*s ∧
    j.n001 + j.n010 + j.n100 + j.n111 = 4*j.n111 := by
  simp only [project, margins, Margins.mk.injEq] at h
  omega

-- A Boolean alarm must vanish on every even residual, since all four
-- have positive probability at zero triple rate. Bound its hit mass.
def mass (j : Joint) (f : Nat → Bool) :=
  (if f 0 then j.n000 else 0) + (if f 1 then j.n001 else 0) +
  (if f 2 then j.n010 else 0) + (if f 3 then j.n011 else 0) +
  (if f 4 then j.n100 else 0) + (if f 5 then j.n101 else 0) +
  (if f 6 then j.n110 else 0) + (if f 7 then j.n111 else 0)

def oddMask (i : Nat) : Bool := [1,2,4,7].contains i

theorem best {s : Nat} (j : Joint) (h : project j = margins s)
    (f : Nat → Bool) (a : f 0 = false) (b : f 3 = false)
    (c : f 5 = false) (d : f 6 = false) :
    mass j f ≤ mass j oddMask ∧ mass j oddMask = 4*j.n111 := by
  have e := law j h
  have exactMass : mass j oddMask = 4*j.n111 := by
    change 0 + j.n001 + j.n010 + 0 + j.n100 + 0 + 0 + j.n111 = 4*j.n111
    omega
  refine ⟨?_, exactMass⟩
  rw [exactMass]
  simp only [mass, a, b, c, d, Bool.false_eq_true, if_false]
  cases f 1 <;> cases f 2 <;> cases f 4 <;> cases f 7 <;> simp <;> omega

-- Every proper observation has an even completion. For a fixed two-bit
-- prefix the missing bit can always complete either parity.
theorem completion (x y : Bool) :
    ∃ z w : Bool, (x ^^ y ^^ z) = false ∧ (x ^^ y ^^ w) = true := by
  cases x <;> cases y <;> decide

theorem noFiniteExclusion (n : Nat) :
    0 < (969 : Nat)^n ∧ 0 < (970 : Nat)^n := by
  constructor <;> apply Nat.pow_pos <;> decide

#print axioms law
#print axioms best
#print axioms completion
#print axioms noFiniteExclusion
end Signal
