import Agenda

namespace Panels
variable {W A T : Type}

/-- One reviewer sees a rectangle. Coverage means the pair is actually
    checked together in a single view. Tags can index views, not people. -/
def Joint (rw : T → W → Prop) (ra : T → A → Prop) (w : W) (a : A) :=
  ∃ t, rw t w ∧ ra t a

def Clean (checked edge : W → A → Prop) := ∀ w a, checked w a → ¬ edge w a

/-- Relative to a fixed external bound 'possible', these are the exact
    checks needed to certify the absence of any adverse cell, assuming
    every subrelation (in particular every singleton) is allowed. -/
theorem complete_iff (possible checked : W → A → Prop) :
    (∀ edge : W → A → Prop, (∀ w a, edge w a → possible w a) →
       Clean checked edge → ∀ w a, ¬ edge w a) ↔
    ∀ w a, possible w a → checked w a := by
  constructor
  · intro always w a allowed
    apply Classical.byContradiction
    intro missing
    let singleton := fun i j => i = w ∧ j = a
    have sub : ∀ i j, singleton i j → possible i j := by
      rintro _ _ ⟨rfl,rfl⟩
      exact allowed
    have clean : Clean checked singleton := by
      rintro _ _ seen ⟨rfl,rfl⟩
      exact missing seen
    exact always singleton sub clean w a ⟨rfl,rfl⟩
  · intro cover edge sub clean w a e
    exact clean w a (cover w a (sub w a e)) e

/-- A clean visible record is consistent with either a completely
    harmless table or an adverse singleton at an unchecked position. -/
theorem twins (checked : W → A → Prop) (w : W) (a : A) (gap : ¬ checked w a) :
    ∃ good bad : W → A → Prop,
      (∀ i j, checked i j → (good i j ↔ bad i j)) ∧
      (∀ i j, ¬ good i j) ∧ bad w a := by
  refine ⟨fun _ _ => False,fun i j => i = w ∧ j = a,?_,fun _ _ h => h,rfl,rfl⟩
  intro i j seen
  constructor
  · exact False.elim
  · rintro ⟨rfl,rfl⟩
    exact gap seen

/-- With coupled possibilities, it suffices to detect each nonempty
    adverse relation somewhere. Individual cell coverage may be excessive. -/
theorem family_iff (family : (W → A → Prop) → Prop) (checked : W → A → Prop) :
    (∀ edge, family edge → Clean checked edge → ∀ w a, ¬ edge w a) ↔
    ∀ edge, family edge → (∃ w a, edge w a) → ∃ w a, checked w a ∧ edge w a := by
  constructor
  · rintro h edge ok ⟨w,a,e⟩
    apply Classical.byContradiction
    exact fun no => h edge ok (fun i j seen bad => no ⟨i,j,seen,bad⟩) w a e
  · intro hit edge ok clean w a e
    obtain ⟨i,j,seen,bad⟩ := hit edge ok ⟨w,a,e⟩
    exact clean i j seen bad

/-- If an action is never presented, even a correct acceptance rule may
    return an empty menu. Restricting the rival set cannot newly defeat a
    retained candidate when the worlds and all visible facts stay fixed. -/
theorem retained {I : Type} (allowed : W → A → Prop) (loss : W → A → Standards.Loss I)
    (defeat : Standards.Loss I → Standards.Loss I → Prop)
    (a : A) (H D) (full : Agenda.Pass allowed loss defeat a
      (fun _ => False) (fun _ => False)) : Agenda.Pass allowed loss defeat a H D :=
  fun w _ => ⟨(full w id).1, fun b hb => (full w id).2 b ⟨hb.1,id⟩⟩

end Panels
#print axioms Panels.complete_iff
#print axioms Panels.twins
#print axioms Panels.family_iff
#print axioms Panels.retained
