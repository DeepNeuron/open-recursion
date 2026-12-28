import Std
import Atomic

namespace MultiCut

/- Each site is an aligned output root, use path, or external anchor.
   A family assigns each site to an output view. The types P and Q
   contain just the producers reached by those sites. -/
variable {I O P Q : Type} (view : I → O) (p : I → P) (q : I → Q)

def Agreement :=
  (∀ i j, view i = view j → (p i = p j ↔ q i = q j)) ∧
  (∀ i j, view i ≠ view j → (p i = p j ↔ q i = q j))

def Coherent := ∃ (f : P → Q) (g : Q → P),
    (∀ x, g (f x) = x) ∧ (∀ y, f (g y) = y) ∧ ∀ i, f (p i) = q i

theorem global_iff (hp : ∀ x, ∃ i, p i = x) (hq : ∀ y, ∃ i, q i = y) :
    Coherent p q ↔ Agreement view p q := by
  constructor
  · rintro ⟨f, g, inv, _, linked⟩
    have key : ∀ i j, p i = p j ↔ q i = q j := by
      intro i j
      rw [← linked, ← linked]
      exact ⟨congrArg f, fun h => (inv _).symm.trans ((congrArg g h).trans (inv _))⟩
    exact ⟨fun i j _ => key i j, fun i j _ => key i j⟩
  · rintro ⟨localEq, across⟩
    have key (i j : I) : p i = p j ↔ q i = q j := by
      by_cases h : view i = view j
      · exact localEq i j h
      · exact across i j h
    let f := fun x => q (Classical.choose (hp x))
    let g := fun y => p (Classical.choose (hq y))
    have hf (i : I) : f (p i) = q i :=
      (key _ i).mp (Classical.choose_spec (hp (p i)))
    have hg (i : I) : g (q i) = p i :=
      (key _ i).mpr (Classical.choose_spec (hq (q i)))
    refine ⟨f, g, ?_, ?_, hf⟩
    · intro x
      obtain ⟨i, rfl⟩ := hp x
      rw [hf, hg]
    · intro y
      obtain ⟨i, rfl⟩ := hq y
      rw [hg, hf]

/-- A retained producer and a virtual use must have the same image.
    This includes uses hidden inside the composite. -/
theorem keepAnchor (h : Coherent p q) (useSite anchor : I)
    (same : p useSite = p anchor) : q useSite = q anchor := by
  obtain ⟨f, _, _, _, hf⟩ := h
  rw [← hf, ← hf, same]

/-- Every escaping use must resolve through an exported slot of the
    correct origin. Repeated occurrences index separate entries of U. -/
def Routes {U : Type} (source : U → P) (origin : O → P) :=
  ∃ route : U → O, ∀ u, origin (route u) = source u

theorem routing_iff {U : Type} (source : U → P) (origin : O → P) :
    Routes source origin ↔ ∀ u, ∃ o, origin o = source u := by
  constructor
  · rintro ⟨f, h⟩ u
    exact ⟨f u, h u⟩
  · intro h
    exact ⟨fun u => Classical.choose (h u), fun u => Classical.choose_spec (h u)⟩

/-- In the fixed-interface model all three obligations are independent
    inputs. This statement does not certify typing or rule choice. -/
theorem contract_iff {U V : Type} (source : U → P) (origin : O → P)
    (E : V → V → Prop) (R : V → Prop) (rank : V → Nat) (bound : Nat)
    (bounded : ∀ v, rank v < bound) (dag : ∀ u v, E u v → rank u < rank v)
    (hp : ∀ x, ∃ i, p i = x) (hq : ∀ y, ∃ i, q i = y) :
    (Routes source origin ∧ Coherent p q ∧ Atomic E R) ↔
    ((∀ u, ∃ o, origin o = source u) ∧ Agreement view p q ∧ ¬ Returns E R) := by
  rw [routing_iff, global_iff view p q hp hq, atomic_iff E R rank bound bounded dag]

end MultiCut
