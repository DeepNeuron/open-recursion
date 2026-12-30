import Std

namespace JointDiscovery

-- k counts exact quarter steps relative to an even lattice origin.
-- f(k) is the learned increment above the lower lattice point.
abbrev Model := Nat → Nat

def rounded (f : Model) (k : Nat) := k / 4 + f k

def periodic (f : Model) : Prop := ∀ k, f k = f (k % 8)

abbrev left (f : Model) : Prop := f 0 = 0 ∧ f 3 = 1 ∧ f 5 = 0
abbrev right (f : Model) : Prop := f 1 = 0 ∧ f 4 = 0 ∧ f 6 = 1 ∧ f 7 = 1
abbrev probe (f : Model) : Prop := f 10 = 0

-- This normal form is read from the frozen 00010011 table.
def joint (k : Nat) : Nat :=
  if k % 8 = 3 ∨ k % 8 ≥ 6 then 1 else 0

def defaultUp (k : Nat) : Nat := if k % 8 ∈ [2,3,6,7] then 1 else 0

-- Error is 4 * rounded(f,k) - k. Avoid truncating negative errors.
def Reflects (f : Model) : Prop :=
  ∀ i j : Nat, (i + j) % 8 = 0 → 4 * (rounded f i + rounded f j) = i + j

theorem joint_fits : periodic joint ∧ left joint ∧ right joint ∧ probe joint := by
  refine ⟨?_, by decide, by decide, by decide⟩
  intro k
  simp [joint]

theorem shared_mistake :
    periodic defaultUp ∧ left defaultUp ∧ right defaultUp ∧
    ¬probe defaultUp ∧ ¬Reflects defaultUp := by
  refine ⟨?_, by decide, by decide, by decide, ?_⟩
  · intro k
    simp [defaultUp]
  · intro h
    exact (by decide : 4 * (rounded defaultUp 2 + rounded defaultUp 6) ≠ 8)
      (h 2 6 rfl)

-- No assumption about the candidate's value range is needed here.
theorem identify (f : Model) (per : periodic f) (a : left f) (b : right f)
    (q : probe f) : f = joint := by
  obtain ⟨f0, f3, f5⟩ := a
  obtain ⟨f1, f4, f6, f7⟩ := b
  have f2 : f 2 = 0 := (per 10).symm.trans q
  funext k
  rw [per k, joint_fits.1 k]
  have cases8 : k % 8 = 0 ∨ k % 8 = 1 ∨ k % 8 = 2 ∨ k % 8 = 3 ∨
      k % 8 = 4 ∨ k % 8 = 5 ∨ k % 8 = 6 ∨ k % 8 = 7 := by omega
  rcases cases8 with h|h|h|h|h|h|h|h <;> rw [h] <;> assumption

-- A genuine nearest-point characterization, including both tie directions.
def EvenNearest (k n : Nat) : Prop :=
  k ≤ 4*n + 2 ∧ 4*n ≤ k + 2 ∧
  ((k = 4*n + 2 ∨ 4*n = k + 2) → n % 2 = 0)

theorem nearest_iff (k n : Nat) : EvenNearest k n ↔ n = rounded joint k := by
  unfold EvenNearest rounded joint
  split <;> omega

theorem reflection : Reflects joint := by
  intro i j h
  unfold rounded joint
  split <;> split <;> omega

theorem earned (f : Model) (per : periodic f) (a : left f) (b : right f)
    (q : probe f) : Reflects f := by
  rw [identify f per a b q]
  exact reflection

-- The same public query is supplied in both ablations. The countermodels
-- stay inside the binary grammar. Each can be distinguished on a missing row.
def rivalA (k : Nat) := if k % 8 = 6 then 0 else joint k
def rivalB (k : Nat) := if k % 8 = 3 then 0 else joint k

theorem neither_alone :
    (periodic rivalA ∧ left rivalA ∧ probe rivalA ∧ ¬Reflects rivalA) ∧
    (periodic rivalB ∧ right rivalB ∧ probe rivalB ∧ ¬Reflects rivalB) := by
  refine ⟨⟨?_, by decide, by decide, ?_⟩, ⟨?_, by decide, by decide, ?_⟩⟩
  · intro k
    simp [rivalA, joint]
  · intro h
    exact (by decide : 4 * (rounded rivalA 2 + rounded rivalA 6) ≠ 8) (h 2 6 rfl)
  · intro k
    simp [rivalB, joint]
  · intro h
    exact (by decide : 4 * (rounded rivalB 3 + rounded rivalB 5) ≠ 8) (h 3 5 rfl)

-- A rule agreeing everywhere through n=37 can fail next. This is a
-- countermodel to extrapolation, not a prediction about the processor.
def patch (k : Nat) := if k = 154 then 1 else joint k

theorem finite_limit :
    (∀ k, k < 152 → patch k = joint k) ∧ ¬periodic patch ∧ ¬Reflects patch := by
  refine ⟨?_, ?_, ?_⟩
  · intro k hk
    simp [patch, show k ≠ 154 by omega]
  · intro h
    exact (by decide : patch 154 ≠ patch (154 % 8)) (h 154)
  · intro h
    exact (by decide : 4 * (rounded patch 154 + rounded patch 6) ≠ 160) (h 154 6 rfl)

-- Each of the eight tested axes also describes an infinite family of pairs.
def Axis (b : Nat) : Prop :=
  ∀ i j : Nat, (i+j) % 8 = b → 4 * (rounded joint i + rounded joint j) = i+j

theorem unique_axis (b : Nat) (bound : b < 8) : Axis b ↔ b = 0 := by
  constructor
  · intro h
    have hb := h 0 b (by simp [Nat.mod_eq_of_lt bound])
    have split : b = 0 ∨ b = 4 := by omega
    rcases split with e|e
    · exact e
    · subst b
      have bad := h 2 2 rfl
      exact False.elim ((by decide : 4 * (rounded joint 2 + rounded joint 2) ≠ 4) bad)
  · rintro rfl
    exact reflection

-- Audit fixture: identical statements can conceal different evidential inputs.
-- Only the earlier theorem 'earned' is used to certify discovery.
theorem viaData (f : Model) (per : periodic f) (a : left f) (b : right f)
    (q : probe f) (_spec : ∀ k, EvenNearest k (rounded f k)) : Reflects f :=
  earned f per a b q

theorem viaSpec (f : Model) (_per : periodic f) (_a : left f) (_b : right f)
    (_q : probe f) (spec : ∀ k, EvenNearest k (rounded f k)) : Reflects f := by
  have eq : f = joint := by
    funext k
    exact Nat.add_left_cancel ((nearest_iff k _).mp (spec k))
  rw [eq]
  exact reflection

end JointDiscovery
