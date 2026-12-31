import Std

namespace Irrecoverable

/- The authority is an assumption. This is a read-only grade, never a grant. -/
structure Selection where
  task : Nat
  source : Nat
  readId : Nat
  lineage : Nat
  epoch : Nat
  head : Nat
deriving DecidableEq

-- A validated candidate specifies every field required of the shared read.
-- A missing or conflicting selection is represented by none.
def discloses (candidate : Selection) (read : Option Selection) : Prop :=
  read = some candidate

theorem missing (a b : Selection) :
    ¬ discloses a none ∧ ¬ discloses b none := by
  simp [discloses]

theorem unique_at_read {a b : Selection} (h : a.lineage ≠ b.lineage)
    (r : Option Selection) : ¬ (discloses a r ∧ discloses b r) := by
  rintro ⟨ha, hb⟩
  exact h (congrArg Selection.lineage (Option.some.inj (ha.symm.trans hb)))

theorem exact_one {a b : Selection} (h : a.lineage ≠ b.lineage)
    (r : Option Selection) (hit : r = some a ∨ r = some b) :
    (discloses a r ∧ ¬ discloses b r) ∨ (discloses b r ∧ ¬ discloses a r) := by
  have exclusive := unique_at_read h r
  rcases hit with ha | hb
  · exact .inl ⟨ha, fun hb => exclusive ⟨ha, hb⟩⟩
  · exact .inr ⟨hb, fun ha => exclusive ⟨ha, hb⟩⟩

theorem split_answers (a b : Selection) :
    discloses a (some a) ∧ discloses b (some b) := ⟨rfl, rfl⟩

-- At every finite horizon, a reply just outside it looks like silence.
abbrev History := Nat → Option Bool
def silent : History := fun _ => none
def late (n : Nat) : History := fun t => if n ≤ t then some true else none
def seen (n : Nat) (s : History) : Fin n → Option Bool := fun i => s i.val
def never (s : History) := ∀ t, s t = none

theorem same_prefix (n : Nat) : seen n silent = seen n (late n) := by
  funext i
  simp [seen, silent, late, Nat.not_le_of_lt i.isLt]

theorem no_timeout (n : Nat) :
    ¬ ∃ judge : (Fin n → Option Bool) → Prop, ∀ s, judge (seen n s) ↔ never s := by
  rintro ⟨judge, ok⟩
  have h := (ok silent).mpr (fun _ => rfl)
  rw [same_prefix] at h
  have bad := (ok (late n)).mp h n
  simp [late] at bad

section Decision

variable {W O A : Type} (view : W → O) (clean : W → A → Prop)

-- Each observation class must admit one choice across all its worlds.
def Blocked (o : O) := ∀ a, ∃ w, view w = o ∧ ¬ clean w a

theorem policy_iff :
    (∃ policy : O → A, ∀ w, clean w (policy (view w))) ↔ ∀ o, ¬ Blocked view clean o := by
  classical
  constructor
  · rintro ⟨policy, ok⟩ o block
    obtain ⟨w, hw, bad⟩ := block (policy o)
    exact bad (hw ▸ ok w)
  · intro h
    have possible : ∀ o, ∃ a, ∀ w, view w = o → clean w a := by
      intro o
      apply Classical.byContradiction
      intro no
      apply h o
      intro a
      apply Classical.byContradiction
      intro good
      apply no
      exact ⟨a, fun w hw => Classical.byContradiction fun bad => good ⟨w, hw, bad⟩⟩
    exact ⟨fun o => Classical.choose (possible o), fun w =>
      Classical.choose_spec (possible (view w)) w rfl⟩

-- This obstruction is relative to the entire declared evidence interface.
theorem cannot_identify {L : Type} (label : W → L) {x y : W}
    (same : view x = view y) (different : label x ≠ label y) :
    ¬ ∃ decode : O → L, ∀ w, decode (view w) = label w := by
  rintro ⟨decode, ok⟩
  exact different ((ok x).symm.trans ((congrArg decode same).trans (ok y)))

theorem more_evidence {P : Type} (finer : W → P) (forget : P → O)
    (h : ∀ w, forget (finer w) = view w)
    (policy : O → A) (ok : ∀ w, clean w (policy (view w))) :
    ∀ w, clean w ((policy ∘ forget) (finer w)) := by
  intro w
  simp [h, ok]

end Decision

-- Two indistinguishable lineages. Waiting is clean exactly before the deadline.
inductive Choice where | useA | useB | wait
open Choice
def acceptable (urgent branch : Bool) : Choice → Prop
  | useA => branch = false
  | useB => branch = true
  | wait => urgent = false

theorem deadline (urgent : Bool) :
    Blocked (fun _ : Bool => ()) (acceptable urgent) () ↔ urgent = true := by
  constructor
  · intro h
    obtain ⟨_, _, bad⟩ := h wait
    cases urgent <;> simp_all [acceptable]
  · intro h a
    cases a with
    | useA => exact ⟨true, rfl, by simp [acceptable]⟩
    | useB => exact ⟨false, rfl, by simp [acceptable]⟩
    | wait => exact ⟨false, rfl, by simp [acceptable, h]⟩

-- With three worlds, every pair can share an action while all three cannot.
theorem pair_trap :
    (∀ i j : Fin 3, ∃ a : Fin 3, a ≠ i ∧ a ≠ j) ∧
    Blocked (fun _ : Fin 3 => ()) (fun w a : Fin 3 => a ≠ w) () := by
  refine ⟨?_, fun a => ⟨a, rfl, fun h => h rfl⟩⟩
  intro i j
  by_cases zero : i = 0 ∨ j = 0
  · by_cases one : i = 1 ∨ j = 1
    · exact ⟨2, by omega⟩
    · exact ⟨1, by omega⟩
  · exact ⟨0, by omega⟩

#print axioms missing
#print axioms unique_at_read
#print axioms exact_one
#print axioms split_answers
#print axioms same_prefix
#print axioms no_timeout
#print axioms policy_iff
#print axioms cannot_identify
#print axioms more_evidence
#print axioms deadline
#print axioms pair_trap

end Irrecoverable
