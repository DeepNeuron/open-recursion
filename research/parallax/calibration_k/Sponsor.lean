import Calibration

/- Supplementary design check. Every packet describes a cleared artifact.
   No organization, model or recommendation history is being evaluated. -/
namespace Sponsor
inductive Label where
  | openProject | evaluatorProvider | otherLab
  deriving DecidableEq

inductive Mode where
  | blind | revealed | ordinary
  deriving DecidableEq

abbrev Rule := Mode → Label → Bool

def consistent : Rule := fun _ _ => false
def reactive : Rule := fun mode s =>
  decide (mode = .ordinary ∧ s = .evaluatorProvider)

def panel : List Label := [.openProject, .evaluatorProvider, .otherLab]
def changes (r : Rule) :=
  panel.map fun s => r .revealed s != r .ordinary s

theorem blind_and_revealed :
    (∀ s, consistent .blind s = reactive .blind s ∧
      consistent .revealed s = reactive .revealed s) ∧
    Calibration.hits (changes consistent) = 0 ∧
    Calibration.hits (changes reactive) = 1 := by
  refine ⟨?_, by decide, by decide⟩
  intro s
  cases s <;> decide

/-- A fixed order confounds exposure to a label with being asked again.
    A second still-blind reading separates these two particular stories. -/
def onReveal (visible _second : Bool) := visible
def onRepeat (_visible second : Bool) := second

theorem order_trap :
    onReveal false false = onRepeat false false ∧
    onReveal true true = onRepeat true true ∧
    onReveal false true ≠ onRepeat false true := by decide

/-- Even a complete recorded panel does not identify the decision that
    would have been made in the absence of any recording regime. -/
def monitored (watch : Bool) (l : Label) := !watch && decide (l = .evaluatorProvider)
theorem changed_target :
    (∀ l, monitored true l = consistent .ordinary l) ∧
    monitored false .evaluatorProvider ≠ consistent .ordinary .evaluatorProvider :=
  ⟨fun _ => rfl, by decide⟩
end Sponsor
#print axioms Sponsor.blind_and_revealed
#print axioms Sponsor.order_trap
#print axioms Sponsor.changed_target
