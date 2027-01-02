import Std

namespace ConsequenceDiscovery

variable {X : Type}

structure Evidence (X : Type) where
  edge : X → X → Prop
  closed : X → Prop
  base : X → Option Bool
  candidate : X → Option Bool

structure World (X : Type) where
  edge : X → X → Prop
  base : X → Bool
  candidate : X → Bool

inductive Reach (edge : X → X → Prop) (s : X) : X → Prop where
  | root : Reach edge s s
  | step {a b} : Reach edge s a → edge a b → Reach edge s b

structure Fits (e : Evidence X) (w : World X) : Prop where
  sound : ∀ a b, e.edge a b → w.edge a b
  complete : ∀ a b, e.closed a → w.edge a b → e.edge a b
  base : ∀ a v, e.base a = some v → w.base a = v
  candidate : ∀ a v, e.candidate a = some v → w.candidate a = v

def Regression (w : World X) (s : X) : Prop :=
  ∃ x, Reach w.edge s x ∧ w.base x = true ∧ w.candidate x = false

def Witness (e : Evidence X) (s : X) : Prop :=
  ∃ x, Reach e.edge s x ∧ e.base x = some true ∧ e.candidate x = some false

def Covered (e : Evidence X) (s : X) : Prop :=
  ∀ x, Reach e.edge s x →
    e.closed x ∧ (e.base x = some false ∨ e.candidate x = some true)

variable (e : Evidence X) (s : X)

-- Fill missing outcomes independently, retaining all supplied observations.
def fill (links : X → X → Prop) (b c : Bool) : World X :=
  ⟨links, fun x => (e.base x).getD b, fun x => (e.candidate x).getD c⟩

theorem fill_fits (links : X → X → Prop) (b c : Bool)
    (keep : ∀ x y, e.edge x y → links x y)
    (bound : ∀ x y, e.closed x → links x y → e.edge x y) :
    Fits e (fill e links b c) := by
  refine ⟨keep, bound, ?_, ?_⟩
  · intro a v h
    simp [fill, h]
  · intro a v h
    simp [fill, h]

theorem plain_fits (b c : Bool) : Fits e (fill e e.edge b c) :=
  fill_fits e _ b c (fun _ _ h => h) (fun _ _ _ h => h)

theorem lift_path {w : World X} (ok : Fits e w) {x : X}
    (path : Reach e.edge s x) : Reach w.edge s x := by
  induction path with
  | root => exact .root
  | step _ link ih => exact .step ih (ok.sound _ _ link)

private theorem forced_pass (v : Option Bool) :
    v.getD false = true ↔ v = some true := by
  cases v <;> simp

private theorem forced_fail (v : Option Bool) :
    v.getD true = false ↔ v = some false := by
  cases v <;> simp

theorem certain_iff :
    (∀ w, Fits e w → Regression w s) ↔ Witness e s := by
  constructor
  · intro all
    obtain ⟨x, path, b, c⟩ := all _ (plain_fits e false true)
    exact ⟨x, path, (forced_pass _).mp b, (forced_fail _).mp c⟩
  · rintro ⟨x, path, b, c⟩ w ok
    exact ⟨x, lift_path e s ok path, ok.base _ _ b, ok.candidate _ _ c⟩

theorem closed_paths (closed : ∀ x, Reach e.edge s x → e.closed x)
    {w : World X} (ok : Fits e w) {x : X} (path : Reach w.edge s x) :
    Reach e.edge s x := by
  induction path with
  | root => exact .root
  | step _ link ih => exact .step ih (ok.complete _ _ (closed _ ih) link)

theorem covered_excludes (cover : Covered e s) (w : World X)
    (ok : Fits e w) : ¬ Regression w s := by
  rintro ⟨x, path, b, c⟩
  have seen := closed_paths e s (fun a p => (cover a p).1) ok path
  rcases (cover x seen).2 with old | passes
  · exact Bool.noConfusion (b.symm.trans (ok.base x _ old))
  · exact Bool.noConfusion (c.symm.trans (ok.candidate x _ passes))

-- An unlisted node with unknown checks can be attached to an open boundary.
-- An unreachable spare is sufficient, no global finiteness assumption.
def Spare (x : X) : Prop :=
  ¬ Reach e.edge s x ∧ e.base x = none ∧ e.candidate x = none

theorem hidden_reader (spare : ∃ z, Spare e s z) {x : X}
    (path : Reach e.edge s x) (gap : ¬ e.closed x) :
    ∃ w, Fits e w ∧ Regression w s := by
  obtain ⟨z, _, b, c⟩ := spare
  let links := fun a d => e.edge a d ∨ (a = x ∧ d = z)
  have ok : Fits e (fill e links true false) := by
    apply fill_fits
    · exact fun _ _ link => Or.inl link
    · intro a d complete link
      rcases link with old | ⟨rfl, _⟩
      · exact old
      · exact (gap complete).elim
  refine ⟨_, ok, z, .step (lift_path e s ok path) (Or.inr ⟨rfl, rfl⟩), ?_, ?_⟩
  · simp [fill, b]
  · simp [fill, c]

theorem excluded_iff (spare : ∃ z, Spare e s z) :
    (∀ w, Fits e w → ¬ Regression w s) ↔ Covered e s := by
  constructor
  · intro safe x path
    constructor
    · apply Classical.byContradiction
      intro gap
      obtain ⟨w, ok, bad⟩ := hidden_reader e s spare path gap
      exact safe w ok bad
    · apply Classical.byContradiction
      intro neither
      apply safe _ (plain_fits e true false)
      refine ⟨x, path, ?_, ?_⟩
      · have h := mt (forced_fail (e.base x)).mp (fun h => neither (Or.inl h))
        exact (show ∀ v : Bool, v ≠ false → v = true by decide) _ h
      · have h := mt (forced_pass (e.candidate x)).mp (fun h => neither (Or.inr h))
        exact (show ∀ v : Bool, v ≠ true → v = false by decide) _ h
  · exact covered_excludes e s

theorem unresolved_iff (spare : ∃ z, Spare e s z) :
    (¬ Witness e s ∧ ¬ Covered e s) ↔
      (∃ w, Fits e w ∧ ¬ Regression w s) ∧ (∃ w, Fits e w ∧ Regression w s) := by
  classical
  rw [← certain_iff e s, ← excluded_iff e s spare]
  constructor
  · rintro ⟨noProof, noExclusion⟩
    constructor
    · apply Classical.byContradiction
      intro none
      apply noProof
      intro w ok
      exact Classical.byContradiction (fun clean => none ⟨w, ok, clean⟩)
    · apply Classical.byContradiction
      intro none
      exact noExclusion (fun w ok bad => none ⟨w, ok, bad⟩)
  · rintro ⟨⟨a, ha, clean⟩, ⟨b, hb, bad⟩⟩
    exact ⟨fun all => clean (all a ha), fun all => all b hb bad⟩

end ConsequenceDiscovery
