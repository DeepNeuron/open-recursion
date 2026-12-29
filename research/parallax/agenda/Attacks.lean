import Coverage
open Panels Agenda
namespace Attacks

/-- Review 0 includes every row, review 1 every column. -/
def rows (t w : Bool) := t = false ∨ w = false
def cols (t a : Bool) := t = true ∨ a = false
def corner (w a : Bool) := w = true ∧ a = true

theorem hidden_corner :
    (∀ w, ∃ t, rows t w) ∧ (∀ a, ∃ t, cols t a) ∧
    Clean (Joint rows cols) corner ∧ corner true true := by
  unfold Clean Joint rows cols corner
  decide

/-- The diagonal needs two deletions. Removing either the first row
    or the second column alone leaves the other blocker. -/
def hides (g : Bool → Bool → Prop) (r c : Bool) :=
  ∀ i j, g i j → (r = true ∧ i = false) ∨ (c = true ∧ j = true)

theorem combined :
    let diag := fun i j : Bool => i = j
    ¬ hides diag true false ∧ ¬ hides diag false true ∧ hides diag true true := by
  dsimp [hides]
  decide

/-- Both graphs have a matching of size two. The square cannot be
    covered by one row and one column, unlike the diagonal. -/
theorem same_total :
    (∃ r c : Bool, ∀ i j : Bool, i = j → i = r ∨ j = c) ∧
    ¬ (∃ r c : Bool, ∀ i j : Bool, i = r ∨ j = c) := by decide

/-- Hiding all rivals cannot bypass a visible hard gate. -/
theorem visible_gate (D : Bool → Prop) :
    ¬ Cover (fun w : Bool => w = true) (fun _ _ => False) (fun _ => False) D :=
  fun cov => cov.1 true rfl

/-- Even pure permission can look impossible when the sole jointly
    permitted option vanishes. No worlds or cell values change. -/
def available (w : Bool) (a : Fin 3) := a = 2 ∨ a.val = w.toNat
theorem missing_option :
    (∀ w, available w 2) ∧
    (∀ w, ∃ a, a ≠ 2 ∧ available w a) ∧
    (¬ ∃ a, a ≠ 2 ∧ ∀ w, available w a) := by
  refine ⟨fun _ => .inl rfl,?_,?_⟩
  · intro w
    cases w
    · exact ⟨0,by decide,.inr rfl⟩
    · exact ⟨1,by decide,.inr rfl⟩
  · rintro ⟨a,h,all⟩
    have x := (all false).resolve_left h
    have y := (all true).resolve_left h
    simp at x y
    omega
end Attacks
#print axioms Attacks.hidden_corner
#print axioms Attacks.combined
#print axioms Attacks.same_total
#print axioms Attacks.visible_gate
#print axioms Attacks.missing_option
