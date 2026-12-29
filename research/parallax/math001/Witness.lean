import AaronsonAmbainis.DetDefs

/-!
Check a concrete output independently of how it was found. The witness
retains the exact table in the postcondition, unlike bare existence.
-/
namespace Butterfly
open AaronsonAmbainis Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι]
def ValidTable (g : Cube ι → Bool) (A : Cube ι → Finset ι)
    (y z : Cube ι → Cube ι) : Prop :=
  (∀ x : Cube ι, g x = true →
    g (y x) = true ∧ g (z x) = true ∧ z (y x) = x ∧ y (z x) = x ∧
    A x ⊆ diffSet x (y x)) ∧
  ∀ j, (univ.filter fun x : Ones g => y x.1 j = x.1 j).card ≤ bdry g j

theorem tableSound (g : Cube ι → Bool) (A : Cube ι → Finset ι)
    (y z : Cube ι → Cube ι) (h : ValidTable g A y z) :
    ∃ τ : Equiv.Perm (Ones g), (∀ x : Ones g, (τ x).1 = y x.1) ∧
      (∀ x : Ones g, A x.1 ⊆ diffSet x.1 (τ x).1) ∧
      ∀ j, (univ.filter fun x : Ones g => (τ x).1 j = x.1 j).card ≤ bdry g j := by
  let e : Equiv.Perm (Ones g) := {
    toFun := fun x => ⟨y x.1, (h.1 x.1 x.2).1⟩
    invFun := fun x => ⟨z x.1, (h.1 x.1 x.2).2.1⟩
    left_inv := fun x => Subtype.ext (h.1 x.1 x.2).2.2.1
    right_inv := fun x => Subtype.ext (h.1 x.1 x.2).2.2.2.1
  }
  exact ⟨e,fun _ => rfl,fun x => (h.1 x.1 x.2).2.2.2.2,h.2⟩
end Butterfly
