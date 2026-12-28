import Std

/-!
Binary overlap model. Each bit tells whether a two-element fibre
is exchanged when passing between patches. All triples here are
edge labels on a hollow triangle. The nerve has no 2-simplex.
-/
namespace ProofComparison

structure Transport where
  xy : Bool
  yz : Bool
  xz : Bool

def loopBit (t : Transport) : Bool := t.xy ^^ t.yz ^^ t.xz

def agrees (a b : Transport) (x y z : Bool) : Prop :=
  (x ^^ y) = (a.xy ^^ b.xy) ∧
  (y ^^ z) = (a.yz ^^ b.yz) ∧
  (x ^^ z) = (a.xz ^^ b.xz)

theorem gluing_iff (a b : Transport) :
    (∃ x y z, agrees a b x y z) ↔ loopBit a = loopBit b := by
  rcases a with ⟨a₁, a₂, a₃⟩
  rcases b with ⟨b₁, b₂, b₃⟩
  constructor
  · rintro ⟨x, y, z, h⟩
    unfold agrees at h
    unfold loopBit
    decide +revert
  · intro h
    refine ⟨false, a₁ ^^ b₁, a₃ ^^ b₃, ?_⟩
    unfold agrees
    unfold loopBit at h
    decide +revert

-- Two differently numbered systems can have the same nonzero class.
example : ∃ x y z, agrees ⟨true, false, false⟩ ⟨false, true, false⟩ x y z :=
  (gluing_iff _ _).mpr rfl

example : ¬ ∃ x y z, agrees ⟨false, false, false⟩ ⟨false, false, true⟩ x y z := by
  rw [gluing_iff]
  decide

#print axioms gluing_iff

end ProofComparison
