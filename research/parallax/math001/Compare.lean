import Butterfly
import AaronsonAmbainis.DetBij.Bijection

open AaronsonAmbainis Finset

-- Both proof terms must elaborate at this single type, including the
-- original two premises. The second term discards both of them.
def Target : Prop :=
  ∀ {ι : Type} [Fintype ι] [DecidableEq ι], LowestUnit → LowestBound →
    ∀ (g : Cube ι → Bool) (A : Cube ι → Finset ι),
      (∀ x : Ones g, IsWing g x.1 (A x.1)) →
      ∃ τ : Equiv.Perm (Ones g), (∀ x : Ones g, A x.1 ⊆ diffSet x.1 (τ x).1) ∧
        ∀ j, (univ.filter fun x : Ones g => (τ x).1 j = x.1 j).card ≤ bdry g j

theorem reference : Target := @DetBij.exists_bijection
theorem candidate : Target := fun {_} _ _ _ _ => Butterfly.constructive

#print axioms reference
#print axioms candidate
