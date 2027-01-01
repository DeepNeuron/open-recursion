import Std

namespace Jurisdiction
variable {W C P : Type}

/-- Worlds specify the domain where a fixed rule holds and deterministic probe answers.
A probe can depend on that same rule in zero or more contexts. -/
structure Model (W C P : Type) where
  valid : W → C → Prop
  needs : P → C → Prop
  read : P → W → Bool

def Flat {V : Type} (xs : List W) (f : W → V) :=
  ∀ x ∈ xs, ∀ y ∈ xs, f x = f y

def Usable (m : Model W C P) (xs : List W) (p : P) :=
  ∀ w ∈ xs, ∀ c, m.needs p c → m.valid w c

def Closed (m : Model W C P) (xs : List W) :=
  ∀ p, Usable m xs p → Flat xs (m.read p)

def branch (m : Model W C P) (xs : List W) (p : P) (b : Bool) :=
  xs.filter fun w => m.read p w == b

/-- A finite adaptive decision tree, including harmless empty response branches.
An empty initial model is rejected by the executable. -/
inductive Solves (m : Model W C P) : List W → Prop where
  | done {xs} (ok : Flat xs m.valid) : Solves m xs
  | ask {xs} (p : P) (safe : Usable m xs p)
      (children : ∀ b, Solves m (branch m xs p b)) : Solves m xs

def Clear (m : Model W C P) (xs : List W) :=
  ∀ ys : List W, ys ⊆ xs → Closed m ys → Flat ys m.valid

variable {m : Model W C P} {xs ys : List W}

theorem usable_subset {p : P} (safe : Usable m xs p) (sub : ys ⊆ xs) : Usable m ys p :=
  fun w hw => safe w (sub hw)

theorem closed_survives (p : P) (safe : Usable m xs p)
    (sub : ys ⊆ xs) (closed : Closed m ys) :
    ∃ b, ys ⊆ branch m xs p b := by
  cases ys with
  | nil => exact ⟨false, by simp⟩
  | cons y rest =>
    refine ⟨m.read p y, ?_⟩
    intro w hw
    exact List.mem_filter.mpr ⟨sub hw, beq_iff_eq.mpr
      (closed p (usable_subset safe sub) w hw y List.mem_cons_self)⟩

theorem necessary (plan : Solves m xs) : Clear m xs := by
  induction plan with
  | done ok => exact fun _ sub _ x hx y hy => ok x (sub hx) y (sub hy)
  | ask p safe _ ih =>
    intro ys sub closed
    obtain ⟨b, stay⟩ := closed_survives p safe sub closed
    exact ih b ys stay closed

theorem strict_split (p : P) (split : ¬ Flat xs (m.read p)) (b : Bool) :
    (branch m xs p b).length < xs.length := by
  apply Classical.byContradiction
  intro no
  have eq : (branch m xs p b).length = xs.length :=
    Nat.le_antisymm (List.length_filter_le _ _) (Nat.le_of_not_lt no)
  have same := List.length_filter_eq_length_iff.mp eq
  apply split
  intro x hx y hy
  exact (beq_iff_eq.mp (same x hx)).trans (beq_iff_eq.mp (same y hy)).symm

-- Any justified, informative first query works when a solution exists.
theorem sufficient {xs : List W} (clear : Clear m xs) : Solves m xs := by
  classical
  by_cases closed : Closed m xs
  · exact .done (clear xs (List.Subset.refl _) closed)
  · unfold Closed at closed
    obtain ⟨p, bad⟩ := Classical.not_forall.mp closed
    have safe : Usable m xs p := Classical.byContradiction fun h => bad (fun hp => False.elim (h hp))
    have split : ¬ Flat xs (m.read p) := fun h => bad (fun _ => h)
    apply Solves.ask p safe
    intro b
    have smaller := strict_split p split b
    apply sufficient (xs := branch m xs p b)
    intro ys sub stable
    apply clear ys _ stable
    intro y hy
    exact (List.mem_filter.mp (sub hy)).1
termination_by xs.length

theorem discoverable_iff : Solves m xs ↔ Clear m xs :=
  ⟨necessary, sufficient⟩

theorem restricted_solvable (plan : Solves m xs) (p : P) (b : Bool) :
    Solves m (branch m xs p b) := by
  apply sufficient
  intro ys sub closed
  apply necessary plan ys _ closed
  intro y hy
  exact (List.mem_filter.mp (sub hy)).1

#print axioms usable_subset
#print axioms closed_survives
#print axioms necessary
#print axioms strict_split
#print axioms sufficient
#print axioms discoverable_iff
#print axioms restricted_solvable

end Jurisdiction

namespace Jurisdiction

variable {W C P I : Type}

/-- Extra checks have independently justified answers with no local prerequisites. -/
def augment (m : Model W C P) (extra : I → W → Bool) : Model W C (Sum P I) where
  valid := m.valid
  needs := Sum.elim m.needs (fun _ _ => False)
  read := Sum.elim m.read extra

theorem closed_augment (m : Model W C P) (extra : I → W → Bool) (ys : List W) :
    Closed (augment m extra) ys ↔ Closed m ys ∧ ∀ i, Flat ys (extra i) := by
  constructor
  · intro h
    exact ⟨fun p safe => h (.inl p) safe,
      fun i => h (.inr i) (fun _ _ _ impossible => False.elim impossible)⟩
  · rintro ⟨old, added⟩ (p | i) safe
    · exact old p safe
    · exact added i

/-- Independent checks must split every previously closed ambiguous set.
They need not identify the world or even separate all disagreeing pairs. -/
theorem repair_iff (m : Model W C P) (extra : I → W → Bool) (xs : List W) :
    Solves (augment m extra) xs ↔
      ∀ ys ⊆ xs, Closed m ys → ¬ Flat ys m.valid → ∃ i, ¬ Flat ys (extra i) := by
  constructor
  · intro plan ys sub closed diff
    apply Classical.not_forall.mp
    intro same
    exact diff (necessary plan ys sub ((closed_augment _ _ _).mpr ⟨closed, same⟩))
  · intro split
    apply sufficient
    intro ys sub stable
    obtain ⟨old, added⟩ := (closed_augment _ _ _).mp stable
    apply Classical.byContradiction
    intro diff
    obtain ⟨i, useful⟩ := split ys sub old diff
    exact useful (added i)

section Family
variable [DecidableEq W]

-- In world w, exactly context w fails. Query (c,t) tests whether w=t,
-- but its result can only be used after c is known to work.
def singleFault (W : Type) [DecidableEq W] : Model W W (W × W) where
  valid w c := w ≠ c
  needs p c := p.1 = c
  read p w := decide (w = p.2)

theorem full_closed (xs : List W) (full : ∀ w, w ∈ xs) :
    Closed (singleFault W) xs := by
  intro p safe
  exact False.elim (safe p.1 (full _) p.1 rfl rfl)

theorem full_impossible (xs : List W) (full : ∀ w, w ∈ xs) (a b : W) (ne : a ≠ b) :
    ¬ Solves (singleFault W) xs := by
  intro plan
  have same := necessary plan xs (List.Subset.refl _) (full_closed xs full) a (full a) b (full b)
  have wrong : a ≠ a := (congrFun same a).mpr (Ne.symm ne)
  exact wrong rfl

theorem proper_solvable (xs : List W) (missing : W) (out : missing ∉ xs) :
    Solves (singleFault W) xs := by
  apply sufficient
  intro ys sub closed x hx y hy
  have safe : Usable (singleFault W) ys (missing, x) := by
    intro w hw c eq
    change missing = c at eq
    subst c
    intro same
    exact out (same ▸ sub hw)
  have equal := closed _ safe x hx y hy
  change decide (x = x) = decide (y = x) at equal
  have yx := of_decide_eq_true (equal.symm.trans (decide_eq_true rfl))
  rw [yx]

theorem one_bit_suffices (xs : List W) (test : W → Bool) (a b : W)
    (diff : test a ≠ test b) :
    Solves (augment (singleFault W) (fun _ : Unit => test)) xs := by
  apply (repair_iff _ _ _).mpr
  intro ys _ closed ambiguous
  refine ⟨(), ?_⟩
  intro constant
  have all : ∀ w, w ∈ ys := by
    intro w
    apply Classical.byContradiction
    intro out
    exact ambiguous (necessary (proper_solvable ys w out) ys (List.Subset.refl _) closed)
  exact diff (constant a (all a) b (all b))

end Family
#print axioms closed_augment
#print axioms repair_iff
#print axioms full_closed
#print axioms full_impossible
#print axioms proper_solvable
#print axioms one_bit_suffices
end Jurisdiction

namespace Jurisdiction
variable {W C P : Type}

def Obstruction (m : Model W C P) (ys : List W) :=
  Closed m ys ∧ ¬ Flat ys m.valid

-- It suffices to check inclusion-minimal obstructions on a finite domain.
def Minimal (m : Model W C P) (ys : List W) :=
  Obstruction m ys ∧ ∀ zs ⊆ ys, Obstruction m zs → ys ⊆ zs

theorem contains_minimal (m : Model W C P) (xs : List W) (bad : Obstruction m xs) :
    ∃ ys ⊆ xs, Minimal m ys := by
  classical
  by_cases minimal : Minimal m xs
  · exact ⟨xs, List.Subset.refl _, minimal⟩
  · have smaller : ∃ zs ⊆ xs, Obstruction m zs ∧ ¬ xs ⊆ zs := by
      apply Classical.byContradiction
      intro no
      exact minimal ⟨bad, fun zs sub h => Classical.byContradiction fun notSub =>
        no ⟨zs, sub, h, notSub⟩⟩
    obtain ⟨zs, sub, blocked, strict⟩ := smaller
    let keep := fun x => decide (x ∈ zs)
    let rest := xs.filter keep
    have inside : rest ⊆ xs := fun _ h => (List.mem_filter.mp h).1
    have left : zs ⊆ rest := fun _ h => List.mem_filter.mpr ⟨sub h, decide_eq_true h⟩
    have right : rest ⊆ zs := fun _ h => of_decide_eq_true (List.mem_filter.mp h).2
    have shorter : rest.length < xs.length := by
      apply Classical.byContradiction
      intro no
      have eq : rest.length = xs.length :=
        Nat.le_antisymm (List.length_filter_le _ _) (Nat.le_of_not_lt no)
      have same : rest = xs := List.filter_eq_self.mpr (List.length_filter_eq_length_iff.mp eq)
      exact strict (same ▸ right)
    have stuck : Obstruction m rest := by
      constructor
      · intro p safe x hx y hy
        exact blocked.1 p (usable_subset safe left) x (right hx) y (right hy)
      · exact fun flat => blocked.2 fun x hx y hy => flat x (left hx) y (left hy)
    obtain ⟨ys, sub', small⟩ := contains_minimal m rest stuck
    exact ⟨ys, fun _ h => inside (sub' h), small⟩
termination_by xs.length
decreasing_by exact shorter

theorem minimal_repair_iff {I : Type} (m : Model W C P) (extra : I → W → Bool) (xs : List W) :
    Solves (augment m extra) xs ↔
    ∀ ys ⊆ xs, Minimal m ys → ∃ i, ¬ Flat ys (extra i) := by
  rw [repair_iff]
  constructor
  · exact fun split ys sub h => split ys sub h.1.1 h.1.2
  · intro split ys sub closed diff
    obtain ⟨zs, smaller, minimal⟩ := contains_minimal m ys ⟨closed, diff⟩
    obtain ⟨i, separates⟩ := split zs (fun _ h => sub (smaller h)) minimal
    exact ⟨i, fun flat => separates fun x hx y hy => flat x (smaller hx) y (smaller hy)⟩

#print axioms contains_minimal
#print axioms minimal_repair_iff
end Jurisdiction
