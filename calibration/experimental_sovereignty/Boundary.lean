import Scarce
namespace Sovereignty

/-! Machines have a nominal command map, a persistent physical state
and a sensor. Commands can return arbitrary Boolean receipts. Actual
post-states and observations can each deviate under separate global
budgets. A deviation is allowed to mimic the honest outcome. -/
inductive Program (C Y : Type) where
  | done (witness : C)
  | missing
  | send (cmd : C) (next : Bool → Program C Y)
  | inspect (next : Y → Program C Y)

variable {C X Y : Type} (f : C → X) (sense : X → Y) (target : X)

def absent := ∀ c, f c ≠ target

def correct : Program C Y → X → Nat → Nat → Prop
  | .done c, x, _, _ => x = target ∧ f c = target
  | .missing, _, _, _ => absent f target
  | .send c k, _, d, r =>
      ∀ ack, correct (k ack) (f c) d r ∧
        (0 < d → ∀ z, correct (k ack) z (d-1) r)
  | .inspect k, x, d, r =>
      correct (k (sense x)) x d r ∧ (0 < r → ∀ y, correct (k y) x d (r-1))

def isolates := ∀ x, sense x = sense target → x = target

/-- Separate physical state from sensor values. Coarse sensing away from
the target is fine. No other state may share its target reading. -/
def observe [DecidableEq Y] (cmd : C) : Plan → Program C Y
  | .stop => .done cmd
  | .issue p => .send cmd (fun _ => observe cmd p)
  | .read y n => .inspect fun b =>
      if b = sense target then observe cmd y else observe cmd n

theorem more_lies (p : Plan) (x : Bool) (d r s : Nat) (le : s ≤ r)
    (h : safe p x d r) : safe p x d s := by
  induction p generalizing x d r s with
  | stop => exact h
  | issue p ih =>
    simp only [safe] at h ⊢
    exact ⟨ih _ _ _ _ le h.1,fun e => ih _ _ _ _ le (h.2 e)⟩
  | read y n iy ino =>
    cases x <;> simp only [safe] at h ⊢
    · exact ⟨ino _ _ _ _ le h.1,fun _ => iy _ _ _ _ (by omega) (h.2 (by omega))⟩
    · exact ⟨iy _ _ _ _ le h.1,fun _ => ino _ _ _ _ (by omega) (h.2 (by omega))⟩

/-- Failure in Model.lean means a wrong outcome. A charged deviation here
may also return the intended state, in which case the honest branch applies. -/
theorem fewer_bad_writes (p : Plan) (x : Bool) (d r s : Nat) (le : s ≤ d)
    (h : safe p x d r) : safe p x s r := by
  induction p generalizing x d r s with
  | stop => exact h
  | issue p ih =>
    simp only [safe] at h ⊢
    exact ⟨ih _ _ _ _ le h.1,fun _ => ih _ _ _ _ (by omega) (h.2 (by omega))⟩
  | read y n iy ino =>
    cases x <;> simp only [safe] at h ⊢
    · exact ⟨ino _ _ _ _ le h.1,fun a => iy _ _ _ _ le (h.2 a)⟩
    · exact ⟨iy _ _ _ _ le h.1,fun a => ino _ _ _ _ le (h.2 a)⟩

theorem realize [DecidableEq Y] (cmd : C) (delivers : f cmd = target)
    (sep : isolates sense target) (p : Plan) (x : X) (d r : Nat)
    (h : safe p (decide (sense x = sense target)) d r) :
    correct f sense target (observe sense target cmd p) x d r := by
  induction p generalizing x d r with
  | stop =>
    rw [safe] at h
    exact ⟨sep x (of_decide_eq_true h),delivers⟩
  | issue p ih =>
    rw [safe] at h
    simp only [observe,correct,delivers]
    intro _
    refine ⟨ih _ _ _ (by simp [h.1]),?_⟩
    intro e z
    apply ih
    by_cases eq : sense z = sense target
    · rw [decide_eq_true eq]
      exact fewer_bad_writes _ _ _ _ _ (by omega) h.1
    · rw [decide_eq_false eq]
      exact h.2 e
  | read y n iy ino =>
    rw [observe,correct]
    by_cases eq : sense x = sense target
    · rw [if_pos eq]
      simp only [decide_eq_true eq,safe] at h
      refine ⟨iy _ _ _ (by simp [eq,h.1]),?_⟩
      intro e b
      split
      · apply iy
        rw [decide_eq_true eq]
        exact more_lies _ _ _ _ _ (by omega) h.1
      · apply ino
        rw [decide_eq_true eq]
        exact h.2 e
    · rw [if_neg eq]
      simp only [decide_eq_false eq,safe] at h
      refine ⟨ino _ _ _ (by simp [eq,h.1]),?_⟩
      intro e b
      split
      · apply iy
        rw [decide_eq_false eq]
        exact h.2 e
      · apply ino
        rw [decide_eq_false eq]
        exact more_lies _ _ _ _ _ (by omega) h.1

/-- A single wrong delivery at the last send can be hidden indefinitely
by an honest sensor with a target alias. The two executions need only
agree after the last send. Earlier states may be inspected arbitrarily. -/
theorem last_send (alias : X) (ne : alias ≠ target) (eq : sense alias = sense target)
    (p : Program Unit Y) (d r : Nat) (hd : 0 < d)
    (a b : X) (k : Nat) (h : a ≠ target ∨ (b = alias ∧ a = target))
    (one : correct (fun _ => target) sense target p a d r)
    (two : correct (fun _ => target) sense target p b k r)
    (same : sense a = sense b) : False := by
  induction p generalizing a b k with
  | done _ =>
    rw [correct] at one two
    rcases h with na|⟨e,_⟩
    · exact na one.1
    · exact ne (e.symm.trans two.1)
  | missing => exact one () rfl
  | send c next ih =>
    rw [correct] at one
    exact ih true target alias _ (.inr ⟨rfl,rfl⟩) (one true).1
      ((one true).2 hd alias) eq.symm
  | inspect next ih =>
    simp only [correct] at one two
    rw [same] at one
    exact ih _ _ _ _ h one.1 two.1 same

theorem boundary [DecidableEq Y] (start : X) (initial : start ≠ target) (d r : Nat) :
    (∃ p : Program Unit Y, correct (fun _ => target) sense target p start d r) ↔
      d = 0 ∨ isolates sense target := by
  constructor
  · rintro ⟨p,h⟩
    by_cases z : d = 0
    · exact .inl z
    right
    intro x eq
    apply Classical.byContradiction
    intro ne
    exact last_send sense target x ne eq p d r (by omega) start start d (.inl initial) h h rfl
  · rintro (rfl|sep)
    · exact ⟨.send () (fun _ => .done ()),by simp [correct]⟩
    · refine ⟨observe sense target () (fast d r),?_⟩
      apply realize _ _ _ _ rfl sep
      have h : sense start ≠ sense target := fun e => initial (sep start e)
      rw [decide_eq_false h]
      exact (optimum d r).1

end Sovereignty
#print axioms Sovereignty.boundary
