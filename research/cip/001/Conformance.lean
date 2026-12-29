import Authority
open CIP001

/- provenance: chatgpt; requested_by: deep-prasad; model: gpt-6.2;
   date: 2026-12-26; limitation_origin: unknown.
   Expectations frozen before first model execution. Synthetic, not an
   independent reproduction; same author as the candidate model. -/

def base : Snapshot := {
  declared := fun _ => 1
  observed := fun _ => 1
  accountability := fun _ => 1
  coverage := true
  humanAuthorized := true
  inScope := true
  reviewIndependent := true
  conflictFree := true
  appeal := true
  revision := 4
  reviewRevision := 4
  epoch := 8
  reviewEpoch := 8
  debt := 0
  founder := false
  genealogy := [10, 20]
}

-- Paired controls: same evidential standard for founder and other actor.
example : Eligible base := by decide
example : Eligible { base with founder := true } := by decide
example : ¬ Eligible { base with founder := true, debt := 7 } := by decide
example : ¬ Eligible { base with debt := 7 } := by decide
example : ¬ Eligible { base with debt := 1, epoch := 9, reviewEpoch := 9 } := by decide
-- A new audit cannot erase unresolved remediation.
example : Eligible { base with debt := 0, epoch := 9, reviewEpoch := 9 } := by decide
-- Hidden or incompletely assessed dependency.
example : ¬ Eligible { base with coverage := false } := by decide
example : ¬ Eligible { base with observed := fun _ => 2 } := by decide
example : Eligible { base with observed := fun _ => 2, accountability := fun _ => 2 } := by decide
-- No compensation: any single uncovered coordinate fails despite surplus on all others.
example : ¬ Eligible { base with accountability := fun i => if i = 0 then 0 else 100 } := by decide
example : ¬ Eligible { base with accountability := fun i => if i = 1 then 0 else 100 } := by decide
example : ¬ Eligible { base with accountability := fun i => if i = 2 then 0 else 100 } := by decide
example : ¬ Eligible { base with accountability := fun i => if i = 3 then 0 else 100 } := by decide
example : ¬ Eligible { base with accountability := fun i => if i = 4 then 0 else 100 } := by decide
example : ¬ Eligible { base with accountability := fun i => if i = 5 then 0 else 100 } := by decide
-- Distinct auditor identity is insufficient when material control conflicts remain.
example : ¬ Eligible { base with conflictFree := false } := by decide
example : ¬ Eligible { base with reviewIndependent := false } := by decide
example : ¬ Eligible { base with reviewRevision := 3 } := by decide
example : ¬ Eligible { base with reviewRevision := 5 } := by decide
example : ¬ Eligible { base with reviewEpoch := 7 } := by decide
example : ¬ Eligible { base with reviewEpoch := 9 } := by decide
example : ¬ Eligible { base with appeal := false } := by decide
-- Competence/ancestry do not substitute for scoped human mandate.
example : ¬ Eligible { base with humanAuthorized := false, genealogy := [10, 11, 12, 13] } := by decide
example : ¬ Eligible { base with inScope := false } := by decide
example : ¬ Eligible { base with declared := fun _ => 3 } := by decide
-- Removing a label does not remove observed power; removing current power
-- does not remove historical ancestry.
example : ¬ Eligible { base with declared := fun _ => 0, observed := fun _ => 2 } := by decide
example : Eligible { base with founder := false, genealogy := [10, 20, 30] } := by decide
example : Eligible { base with observed := fun _ => 0, declared := fun _ => 0 } := by decide
example : (appendEvent base 30).genealogy = [10, 20, 30] := by decide
example : 10 ∈ (appendEvent base 30).genealogy := by decide
example : (appendEvent (appendEvent base 30) 40).genealogy = [10, 20, 30, 40] := by decide
example : ({ base with declared := fun _ => 0, observed := fun _ => 0 } : Snapshot).genealogy = [10, 20] := by decide
