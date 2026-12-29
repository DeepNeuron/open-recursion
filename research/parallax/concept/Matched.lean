import Concept

namespace Birth
open Concept

structure Case where
  p : Bool
  x : Bool
  y : Bool
  deriving DecidableEq

-- Two independent switches: use the new measurement, retain the challenge.
structure Arm where
  fresh : Bool
  keep : Bool
  deriving DecidableEq

def old (c : Case) := (c.p,c.x)
def task (c : Case) (a : Bool) := a = c.y
def view (a : Arm) (c : Case) :=
  (if a.keep then c.p else false, if a.fresh then c.y else c.x)
def allCases := [false,true].flatMap fun p =>
  [false,true].flatMap fun x => [false,true].map fun y => Case.mk p x y
def routine := allCases.filter fun c => c.x == c.y
def stress := allCases.filter fun c => c.x != c.y
def score (cases : List Case) (f : Case → Bool) := cases.countP fun c => f c == c.y
def fidelity (a : Arm) := allCases.countP fun c => (view a c).1 == c.p

theorem matched (a : Arm) :
    score routine (fun _ => false) = 2 ∧ score routine (Prod.snd ∘ view a) = 4 ∧
    score stress (Prod.snd ∘ view a) = (if a.fresh then 4 else 0) ∧
    fidelity a = (if a.keep then 8 else 4) := by
  rcases a with ⟨_|_,_|_⟩ <;> decide

theorem routine_tie (a b : Arm) (c : Case) (h : c.x = c.y) :
    (view a c).2 = (view b c).2 := by simp [view,h]

theorem beyond_old : ¬ Fits task old := by
  rintro ⟨d,h⟩
  have e : false = true :=
    (h ⟨false,false,false⟩).symm.trans (h ⟨false,false,true⟩)
  contradiction

theorem new_task_iff (a : Arm) : Fits task (view a) ↔ a.fresh = true := by
  constructor
  · rintro ⟨d,h⟩
    apply Classical.byContradiction
    intro no
    have eq : view a ⟨false,false,false⟩ = view a ⟨false,false,true⟩ := by
      simp [view,no]
    have e : false = true := (h ⟨false,false,false⟩).symm.trans
      ((congrArg d eq).trans (h ⟨false,false,true⟩))
    contradiction
  · intro yes
    exact ⟨Prod.snd,fun c => by simp [task,view,yes]⟩

theorem preserves_iff (a : Arm) : Determines (view a) Case.p ↔ a.keep = true := by
  constructor
  · intro det
    apply Classical.byContradiction
    intro no
    have e : false = true :=
      det ⟨false,false,false⟩ ⟨true,false,false⟩ (by simp [view,no])
    contradiction
  · intro yes x y e
    simpa [view,yes] using congrArg Prod.fst e

theorem mixed :
    Fits task (view ⟨true,false⟩) ∧ ¬Determines (view ⟨true,false⟩) Case.p := by
  rw [new_task_iff, preserves_iff]
  decide

theorem canonical :
    Coarsest (Joint task Case.p) (view ⟨true,true⟩) := by
  constructor
  · exact ⟨Prod.swap,fun c => ⟨rfl,rfl⟩⟩
  · intro f h x y e
    have a : x.y = y.y := (h x).1.symm.trans ((congrArg Prod.fst e).trans (h y).1)
    have b : x.p = y.p := (h x).2.symm.trans ((congrArg Prod.snd e).trans (h y).2)
    exact Prod.ext b a

-- A more detailed label may be sufficient yet fail universality.
theorem nuisance : Fits (Joint task Case.p) id ∧ ¬ Coarsest (Joint task Case.p) id := by
  refine ⟨⟨fun c => (c.y,c.p),fun c => ⟨rfl,rfl⟩⟩,?_⟩
  intro h
  have e := universal _ _ _ h canonical.1 ⟨false,false,false⟩ ⟨false,true,false⟩ rfl
  contradiction

-- Once y belongs to the inherited vocabulary the very same successful
-- readout can be a refinement. No behavior identifies its provenance.
theorem rich_old : Fits task (fun c => (old c,c.y)) :=
  ⟨Prod.snd,fun _ => rfl⟩

-- A behavioral audit with separate channels. A single off-diagonal case
-- with p=true identifies both switches if both channels are observed.
theorem probe_iff (c : Case) :
    (∀ a b, view a c = view b c → a = b) ↔ c.p = true ∧ c.x ≠ c.y := by
  constructor
  · intro identify
    constructor
    · apply Classical.byContradiction
      intro no
      have := identify ⟨false,false⟩ ⟨false,true⟩ (by simp [view,no])
      contradiction
    · intro eq
      have := identify ⟨false,false⟩ ⟨true,false⟩ (by simp [view,eq])
      contradiction
  · rcases c with ⟨_|_,_|_,_|_⟩ <;> simp [view]
    all_goals rintro ⟨_|_,_|_⟩ ⟨_|_,_|_⟩ <;> decide

end Birth
