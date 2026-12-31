import Order

/-!
Supplemental corollaries after the registered panel. Reuse Order.lean.
A theory that permits reset and single inputs can contradict an archive
or produce exactly one candidate. We can characterize which happens,
even if the actual mechanism has several direct contributors.
-/
namespace Provisional

variable {V : Type} {E : V → V → Prop} (wf : WellFounded (fun y x => Path E x y))
  (D : V → Prop)

def narrow (B : V → Prop) := ∀ i j, B i → B j → i = j

def fits (E : V → V → Prop) (D B : V → Prop) :=
  narrow B ∧ hits E B = hits E D

-- The maximal ancestors alone explain all the observed pulses.
include wf in
theorem minimalFits :
    hits E (maximal E (hits E D)) = hits E D :=
  (interval wf _).mpr ⟨fun _ h => h, fun _ h => h.1⟩

-- If a narrow explanation exists, it must be exactly that set.
include wf in
theorem onlyCandidate (B : V → Prop) (ok : fits E D B) :
    B = maximal E (hits E D) := by
  obtain ⟨lo, hi⟩ := (interval wf B).mp ok.2
  funext i
  apply propext
  refine ⟨fun b => ?_, lo i⟩
  have seen := hi i b
  rw [← minimalFits wf D] at seen
  obtain ⟨j, _, m⟩ := seen
  exact (ok.1 j i (lo j m) b) ▸ m

include wf in
theorem narrowPossible :
    (∃ B, fits E D B) ↔ narrow (maximal E (hits E D)) := by
  constructor
  · rintro ⟨B, ok⟩
    rw [← onlyCandidate wf D B ok]
    exact ok.1
  · intro h
    exact ⟨_, h, minimalFits wf D⟩

-- A visible extra direct input invalidates the entire narrow family.
include wf in
theorem isolationRefutes (i : V) (extra : ¬ maximal E (hits E D) i) :
    ¬ ∃ B, fits E D B ∧ B i := by
  rintro ⟨B, ok, b⟩
  rw [onlyCandidate wf D B ok] at b
  exact extra b

-- Within the narrow family, a unique but wrong answer is equivalent
-- to a narrow maximal set and a genuinely non-narrow generating set.
include wf in
theorem wrongCertainty :
    (∃ B, fits E D B ∧ B ≠ D ∧ ∀ C, fits E D C → C = B) ↔
      narrow (maximal E (hits E D)) ∧ ¬ narrow D := by
  constructor
  · rintro ⟨B, ok, wrong, unique⟩
    exact ⟨(narrowPossible wf D).mp ⟨B, ok⟩,
      fun h => wrong (unique D ⟨h, rfl⟩).symm⟩
  · rintro ⟨small, large⟩
    exact ⟨_, ⟨small, minimalFits wf D⟩, fun eq => large (eq ▸ small),
      fun C => onlyCandidate wf D C⟩

end Provisional
