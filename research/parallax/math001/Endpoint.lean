import Walk
import AaronsonAmbainis.DetDefs

namespace Butterfly
open AaronsonAmbainis Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι]
variable (g : Cube ι → Bool) (A : Cube ι → Finset ι)

/-- Data left at a missing red edge in the layered phase.
Only second marks are charged here. All other costs are nonnegative.
The first two conditions say where a first mark is permitted and
that neither kind of mark is present on a prescribed bit. -/
structure Endpoint where
  y : Equiv.Perm (Ones g)
  u : Ones g → Ones g
  p : Ones g → Finset ι
  q : Ones g → Finset ι
  allowed : ∀ x, p x ⊆ A x.1
  stopped : ∀ x j, j ∈ A x.1 → j ∉ p x ∧ j ∉ q x
  firstStep : ∀ x j, j ∉ p x → (u x).1 j = x.1 j
  secondStep : ∀ x j, (y x).1 j = (u x).1 j → j ∈ q x
  cap : ∀ j, (univ.filter fun x => j ∈ q x).card ≤ bdry g j

theorem endpoint (e : Endpoint g A) :
    (∀ x : Ones g, A x.1 ⊆ diffSet x.1 (e.y x).1) ∧
    ∀ j, (univ.filter fun x : Ones g => (e.y x).1 j = x.1 j).card ≤ bdry g j := by
  have mark (x : Ones g) (j : ι) (h : (e.y x).1 j = x.1 j) : j ∈ e.q x := by
    have noP : j ∉ e.p x := fun a => (e.stopped x j (e.allowed x a)).1 a
    exact e.secondStep x j (h.trans (e.firstStep x j noP).symm)
  constructor
  · intro x j hj
    exact mem_filter.mpr ⟨mem_univ _, fun h => (e.stopped x j hj).2 (mark x j h.symm)⟩
  · intro j
    apply le_trans _ (e.cap j)
    apply card_le_card
    intro x hx
    exact mem_filter.mpr ⟨mem_univ _,mark x j (mem_filter.mp hx).2⟩

/-- Conditional interface for a finite implementation. The selected
permutation is tied to the reached state. The premises about the full
state machine still require proof for a concrete implementation. -/
theorem walkToPSI {S : Type} [Fintype S] (R B : S → S)
    (r : Function.Involutive R) (b : Function.Involutive B) (free : ∀ t, B t ≠ t)
    (s : S) (start : R s = s) (out : S → Equiv.Perm (Ones g))
    (classify : ∀ t, R t = t → t ≠ s → ∃ e : Endpoint g A, e.y = out t) :
    ∃ k : ℕ, 0 < k ∧ 2*k ≤ Fintype.card S ∧
      ∃ τ : Equiv.Perm (Ones g), τ = out ((R ∘ B)^[k] s) ∧
      (∀ x : Ones g, A x.1 ⊆ diffSet x.1 (τ x).1) ∧
      ∀ j, (univ.filter fun x : Ones g => (τ x).1 j = x.1 j).card ≤ bdry g j := by
  obtain ⟨k,hk,hb,hr,hn⟩ := walk R B r b free s start
  obtain ⟨e,he⟩ := classify _ hr hn
  exact ⟨k,hk,hb,e.y,he,endpoint g A e⟩

end Butterfly
#print axioms Butterfly.walkToPSI
