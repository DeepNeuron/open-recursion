import Boundary
namespace Extended.Witness

inductive Site where | I | J | X | Y
  deriving DecidableEq
open Site

abbrev outside (i : Site) := i = X ∨ i = Y

-- A vote reads a and b, then consults c only in case of disagreement.
def vote (a b c : Site) (s : State Site) : Bool :=
  if s a = s b then s a else s c

def consulted (a b c : Site) (s : State Site) (i : Site) : Prop :=
  i = a ∨ i = b ∨ (s a ≠ s b ∧ i = c)

def usesOutside (a b c : Site) (g : Bool) : Prop :=
  ∃ i, outside i ∧ consulted a b c (fun _ => g) i

theorem sameOutputs : vote I J X = vote X I J := by
  funext s
  unfold vote
  cases s I <;> cases s J <;> cases s X <;> rfl

theorem differentAccess (g : Bool) : ¬usesOutside I J X g ∧ usesOutside X I J g := by
  constructor
  · rintro ⟨i,out,read⟩
    cases i <;> simp_all [consulted,outside]
  · exact ⟨X, Or.inl rfl, Or.inl rfl⟩

-- Even the whole response function is insufficient. Any sequence of
-- endpoint queries contains at most this information.
theorem noOutputClassifier (g : Bool) :
    ¬∃ classify : Policy Site → Prop,
      (classify (vote I J X) ↔ usesOutside I J X g) ∧
      (classify (vote X I J) ↔ usesOutside X I J g) := by
  rintro ⟨_,h,k⟩
  rw [sameOutputs] at h
  exact (differentAccess g).1 (h.mp (k.mpr (differentAccess g).2))

-- An outside contribution can be compulsory even though each individual
-- outside site can be replaced. Here the three voters are I, X and Y.
theorem outsideWithoutIndividual :
    (∀ k, protects (vote I X Y) k → ∃ i, k i ∧ outside i) ∧
    (∀ i, ¬mandatory (vote I X Y) i) := by
  constructor
  · apply (outsideRequired _ _).mpr
    intro h
    let s : State Site := fun i => decide (outside i)
    have e := h false s (by intro i hi; exact decide_eq_false hi)
    have v : vote I X Y s = true := by rfl
    simp [v] at e
  · intro i
    rw [singleFlip _ (by intro g; simp [vote])]
    rintro ⟨g,bad⟩
    cases i <;> cases g <;> exact bad rfl

-- A probe that induces an internal-first order can report a perfectly
-- consistent timing signature of the wrong unmonitored route.
def normal : Route Site := fun _ i => decide (i = X ∨ i = I)
def watched : Route Site := fun _ i => decide (i = I ∨ i = J)
def reactive (g : Bool) (i : Site) : Nat := if watched g i then 1 else 0

theorem reroute : faithful watched reactive ∧ ¬faithful normal reactive := by
  refine ⟨fun _ _ => rfl, fun ok => ?_⟩
  have e : (0 : Nat) = 1 := ok false X
  contradiction

end Extended.Witness

#print axioms Extended.Witness.noOutputClassifier
#print axioms Extended.Witness.outsideWithoutIndividual
#print axioms Extended.Witness.reroute
