import Calibration
namespace Sovereignty

variable {C X Y : Type} [Nonempty C] (sense : X → Y) (target : X)

/-- Two constant actuators, one working and one incapable, can produce
exactly the same transcript even with no faults at all. -/
theorem twins (x : X) (ne : x ≠ target) (e : sense x = sense target)
    (p : Program C Y) (a b : X) (eq : sense a = sense b) (d r : Nat)
    (yes : correct (fun _ => target) sense target p a d r)
    (no : correct (fun _ => x) sense target p b d r) : False := by
  induction p generalizing a b with
  | done _ =>
    rw [correct] at no
    exact ne no.2
  | missing => exact yes (Classical.choice (inferInstance : Nonempty C)) rfl
  | send _ _ ih =>
    rw [correct] at yes no
    exact ih true _ _ e.symm (yes true).1 (no true).1
  | inspect _ ih =>
    rw [correct] at yes no
    rw [eq] at yes
    exact ih _ _ _ eq yes.1 no.1

theorem uniform_boundary [DecidableEq Y] (menu : List C) (complete : ∀ c, c ∈ menu)
    (start : X) (d r : Nat) :
    (∃ p : Program C Y, ∀ f : C → X, correct f sense target p start d r) ↔
      isolates sense target := by
  constructor
  · rintro ⟨p,h⟩ x e
    apply Classical.byContradiction
    intro ne
    exact twins sense target x ne e p start start rfl d r (h _) (h _)
  · intro sep
    exact ⟨search sense target d r menu,fun f =>
      unknown_map sense target sep d r menu complete f start⟩

/-- Requiring a uniform solution for every requested setting upgrades
target separation to full injectivity. Unreachable requests must be
identified as such, even on a machine with no delivery faults. -/
theorem every_setting [DecidableEq Y] (menu : List C) (complete : ∀ c, c ∈ menu)
    (start : X) (d r : Nat) :
    (∀ t : X, ∃ p : Program C Y, ∀ f : C → X, correct f sense t p start d r) ↔
      (∀ a b, sense a = sense b → a = b) := by
  constructor
  · intro h a b e
    exact (uniform_boundary sense b menu complete start d r).mp (h b) a e
  · intro inj t
    exact (uniform_boundary sense t menu complete start d r).mpr (fun a e => inj a t e)

/-- A retry also replaces the state being measured. Its bundled report is
truthful except for up to r errors. No separate read operation exists. -/
inductive Batch where
  | done
  | send (k : Bool → Batch)

def reliable : Batch → Bool → Nat → Nat → Prop
  | .done, x, _, _ => x = true
  | .send k, _, d, r => ∀ actual reply : Bool,
      (actual = false → 0 < d) → (actual ≠ reply → 0 < r) →
      reliable (k reply) actual (if actual then d else d-1)
        (if actual = reply then r else r-1)

theorem last_retry (p : Batch) (a : Bool) (d r : Nat)
    (honest : reliable p a 1 1) (failed : reliable p false d r) : False := by
  induction p generalizing a d r with
  | done => simp [reliable] at failed
  | send _ ih =>
    rw [reliable] at honest
    exact ih true true 0 0 (honest true true (by simp) (by simp))
      (honest false true (by simp) (by simp))

theorem bundled_impossible (p : Batch) : ¬ reliable p false 1 1 :=
  fun h => last_retry p false 1 1 h h

end Sovereignty
#print axioms Sovereignty.uniform_boundary
#print axioms Sovereignty.bundled_impossible
#print axioms Sovereignty.every_setting
