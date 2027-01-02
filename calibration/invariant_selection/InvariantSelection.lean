import Std

namespace InvariantSelection

variable {I F : Type}
-- I ranges over the candidate invariants. F indexes the modeled failures.
-- lost f i means that failure f violates invariant i.
variable (lost : F → I → Prop) (required : I → Prop)

def Valid (plan : I → Prop) : Prop :=
  (∀ i, required i → plan i) ∧ ∀ f, ∃ i, plan i ∧ lost f i

def Minimal (plan : I → Prop) : Prop :=
  Valid lost required plan ∧
  ∀ smaller, Valid lost required smaller → (∀ i, smaller i → plan i) →
    ∀ i, plan i → smaller i

def Witness (plan : I → Prop) (i : I) : Prop :=
  ∃ f, lost f i ∧ ∀ j, plan j → lost f j → j = i

-- A failure that violates none of the candidates defeats even the full set.
theorem feasible_iff :
    (∃ plan, Valid lost required plan) ↔ ∀ f, ∃ i, lost f i := by
  constructor
  · rintro ⟨_, _, hits⟩ f
    obtain ⟨i, _, h⟩ := hits f
    exact ⟨i, h⟩
  · intro all
    refine ⟨fun _ => True, fun _ _ => trivial, ?_⟩
    intro f
    obtain ⟨i, h⟩ := all f
    exact ⟨i, trivial, h⟩

theorem drop_iff (plan : I → Prop) (ok : Valid lost required plan) (i : I) :
    Valid lost required (fun j => plan j ∧ j ≠ i) ↔
      ¬ required i ∧ ¬ Witness lost plan i := by
  constructor
  · intro valid
    refine ⟨fun r => (valid.1 i r).2 rfl, ?_⟩
    rintro ⟨f, _, only⟩
    obtain ⟨j, ⟨hj, ne⟩, bad⟩ := valid.2 f
    exact ne (only j hj bad)
  · rintro ⟨optional, none⟩
    refine ⟨fun j r => ⟨ok.1 j r, fun e => optional (e ▸ r)⟩, ?_⟩
    intro f
    apply Classical.byContradiction
    intro miss
    have only : ∀ j, plan j → lost f j → j = i := by
      intro j hj bad
      apply Classical.byContradiction
      intro ne
      exact miss ⟨j, ⟨hj, ne⟩, bad⟩
    obtain ⟨j, hj, bad⟩ := ok.2 f
    exact none ⟨f, (only j hj bad) ▸ bad, only⟩

-- A private witness makes an optional choice indispensable in this plan.
theorem minimal_iff (plan : I → Prop) :
    Minimal lost required plan ↔ Valid lost required plan ∧
      ∀ i, plan i → ¬ required i → Witness lost plan i := by
  classical
  constructor
  · rintro ⟨ok, minimal⟩
    refine ⟨ok, ?_⟩
    intro i hi optional
    apply Classical.byContradiction
    intro none
    have valid := (drop_iff lost required plan ok i).mpr ⟨optional, none⟩
    exact (minimal _ valid (fun _ h => h.1) i hi).2 rfl
  · rintro ⟨ok, witnesses⟩
    refine ⟨ok, ?_⟩
    intro smaller valid sub i hi
    by_cases r : required i
    · exact valid.1 i r
    obtain ⟨f, _, only⟩ := witnesses i hi r
    obtain ⟨j, hj, bad⟩ := valid.2 f
    exact (only j (sub j hj) bad) ▸ hj

-- Use all candidates here. Uniqueness inside one plan is weaker.
theorem forced_iff (possible : ∃ plan, Valid lost required plan) (i : I) :
    (∀ plan, Valid lost required plan → plan i) ↔
      required i ∨ Witness lost (fun _ => True) i := by
  classical
  constructor
  · intro forced
    by_cases r : required i
    · exact Or.inl r
    right
    apply Classical.byContradiction
    intro none
    have full : Valid lost required (fun _ => True) := by
      refine ⟨fun _ _ => trivial, ?_⟩
      intro f
      obtain ⟨j, bad⟩ := (feasible_iff lost required).mp possible f
      exact ⟨j, trivial, bad⟩
    have valid := (drop_iff lost required _ full i).mpr ⟨r, none⟩
    exact (forced _ valid).2 rfl
  · intro why plan ok
    rcases why with r | ⟨f, _, only⟩
    · exact ok.1 i r
    obtain ⟨j, hj, bad⟩ := ok.2 f
    exact (only j trivial bad) ▸ hj

-- A new caller may force an additional choice. It cannot erase an old
-- obligation while keeping the previous cases and requirements.
theorem forced_persists {G : Type} (more : G → I → Prop)
    (extendsCases : ∀ f, ∃ g, ∀ i, more g i ↔ lost f i)
    (i : I) (forced : ∀ plan, Valid lost required plan → plan i)
    (plan : I → Prop) (ok : Valid more required plan) : plan i := by
  apply forced plan
  refine ⟨ok.1, ?_⟩
  intro f
  obtain ⟨g, same⟩ := extendsCases f
  obtain ⟨j, hj, bad⟩ := ok.2 g
  exact ⟨j, hj, (same j).mp bad⟩

-- Process a finite list of optional deletions. If a deletion was blocked by
-- a private witness, later shrinking keeps it blocked.
theorem shrink (xs : List I) (plan : I → Prop) (ok : Valid lost required plan) :
    ∃ sub, Valid lost required sub ∧ (∀ i, sub i → plan i) ∧
      ∀ i, i ∈ xs → sub i → ¬ required i → Witness lost sub i := by
  classical
  induction xs generalizing plan with
  | nil => exact ⟨plan, ok, fun _ h => h, by simp⟩
  | cons x xs ih =>
    by_cases can : Valid lost required (fun j => plan j ∧ j ≠ x)
    · obtain ⟨sub, good, incl, cert⟩ := ih _ can
      refine ⟨sub, good, fun i hi => (incl i hi).1, ?_⟩
      intro i mem hi opt
      rcases List.mem_cons.mp mem with e | tail
      · exact ((incl i hi).2 e).elim
      · exact cert i tail hi opt
    · obtain ⟨sub, good, incl, cert⟩ := ih _ ok
      refine ⟨sub, good, incl, ?_⟩
      intro i mem hi opt
      rcases List.mem_cons.mp mem with e | tail
      · subst i
        have w : Witness lost plan x := by
          apply Classical.byContradiction
          intro none
          exact can ((drop_iff lost required plan ok x).mpr ⟨opt, none⟩)
        obtain ⟨f, bad, only⟩ := w
        exact ⟨f, bad, fun j hj => only j (incl j hj)⟩
      · exact cert i tail hi opt

theorem minimal_subset (xs : List I) (all : ∀ i, i ∈ xs)
    (plan : I → Prop) (ok : Valid lost required plan) :
    ∃ sub, Minimal lost required sub ∧ ∀ i, sub i → plan i := by
  obtain ⟨sub, good, incl, cert⟩ := shrink lost required xs plan ok
  exact ⟨sub, (minimal_iff lost required sub).mpr
    ⟨good, fun i => cert i (all i)⟩, incl⟩

-- Intersecting just the minimal sets gives all and only the forced choices.
theorem minimal_forced_iff (xs : List I) (all : ∀ i, i ∈ xs)
    (possible : ∃ plan, Valid lost required plan) (i : I) :
    (∀ plan, Minimal lost required plan → plan i) ↔
      required i ∨ Witness lost (fun _ => True) i := by
  rw [← forced_iff lost required possible i]
  constructor
  · intro h plan ok
    obtain ⟨sub, minimal, incl⟩ := minimal_subset lost required xs all plan ok
    exact incl i (h sub minimal)
  · exact fun h plan minimal => h plan minimal.1

end InvariantSelection
