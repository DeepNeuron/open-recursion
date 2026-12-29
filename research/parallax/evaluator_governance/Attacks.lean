import Policy
import Standards

namespace Attacks
open Governance Standards

/-- Three actions. World w forbids w alone. -/
def triangle (w a : Fin 3) : Prop := w ≠ a

theorem pairwise_trap :
    (∀ u v, ∃ a, triangle u a ∧ triangle v a) ∧
    (¬ ∃ f, Sound triangle (fun _ (_ : Unit) => True) f) := by
  constructor
  · intro u v
    unfold triangle
    by_cases zero : u ≠ 0 ∧ v ≠ 0
    · exact ⟨0,zero⟩
    by_cases one : u ≠ 1 ∧ v ≠ 1
    · exact ⟨1,one⟩
    exact ⟨2,by omega⟩
  · exact (tight (Fin 3)).1

/-- One verified distinction is enough here, though the false branch
    still has two possible worlds. -/
theorem one_bit :
    ∃ f, Sound triangle (fun w (r : Bool) => decide (w = 0) = r) f := by
  refine ⟨(fun r => if r then 1 else 0), ?_⟩
  unfold Sound triangle
  decide

/-- Unrestricted advice can acquire spurious power if taken as evidence
    that excludes the inconvenient world. -/
theorem unsupported_restriction :
    Sound (fun w a : Bool => w = a) (fun w r => w = r) id ∧
    ¬ ∃ f, Sound (fun w a : Bool => w = a) (fun _ (_ : Bool) => True) f := by
  constructor
  · exact fun _ _ h => h
  · rintro ⟨f,h⟩
    exact Bool.false_ne_true ((h false true trivial).trans (h true true trivial).symm)

/-- Swapping two indistinguishable actions preserves the problem.
    A deterministic selection respecting that swap would be a fixed point. -/
theorem no_neutral_tiebreak :
    ¬ ∃ pick : (Bool → Prop) → Bool, ∀ menu,
      pick (fun a => menu (!a)) = !(pick menu) := by
  rintro ⟨pick,h⟩
  have impossible : ∀ b : Bool, b ≠ !b := by decide
  exact impossible _ (h (fun _ => True))

def pair (x y : Nat) : Loss Bool := fun i => if i then y else x

/-- Pausing (false) loses time. In the second world review (true)
    carries exposure. Treating any loss as zero is an empirical premise. -/
def review (w a : Bool) : Loss Bool :=
  if a then pair w.toNat 0 else pair 0 1

theorem unique_survivor :
    (∀ w : Bool, Front (fun _ => True) (review w) true) ∧
    ¬ Front (fun _ => True) (review false) false ∧
    ¬ ∃ a, ∀ w, Best (fun _ => True) (review w) a := by
  unfold Front Best Better Weak
  decide

/-- Each action is undominated in both worlds. The fixed choice true
    would need u(1,0) ≤ u(0,1) and u(0,2) ≤ u(1,0) simultaneously. -/
def reversal (w a : Bool) : Loss Bool :=
  if w then (if a then pair 0 2 else pair 1 0)
  else (if a then pair 1 0 else pair 0 1)

theorem changing_justification :
    (∀ w a : Bool, Front (fun _ => True) (reversal w) a) ∧
    ¬ ∃ u, StrictLoss u ∧ ∀ w, Minimizes (fun _ => True) (reversal w) true u := by
  constructor
  · unfold Front Better Weak
    decide
  · rintro ⟨u,hu,h⟩
    have h₁ : u (pair 1 0) ≤ u (pair 0 1) := (h false).2 false trivial
    have h₂ : u (pair 0 2) ≤ u (pair 1 0) := (h true).2 false trivial
    have strict : Better (pair 0 1) (pair 0 2) := by unfold Better Weak; decide
    exact Nat.not_lt_of_ge (Nat.le_trans h₂ h₁) (hu _ _ strict)

end Attacks
#print axioms Attacks.pairwise_trap
#print axioms Attacks.one_bit
#print axioms Attacks.unsupported_restriction
#print axioms Attacks.no_neutral_tiebreak
#print axioms Attacks.unique_survivor
#print axioms Attacks.changing_justification
