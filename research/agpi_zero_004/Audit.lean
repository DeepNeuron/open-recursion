import Std

namespace Audit
-- One recorded data question. Even if a guess depends on previous replies,
-- fixing this transcript fixes every question on the path.
structure Step where
  guess : Bool
  reply : Bool

def Step.bit (s : Step) : Bool := if s.reply then s.guess else !s.guess
def draft (xs : List Step) := xs.map Step.bit

-- Count false replies, retaining whether the preceding prefix agrees.
def cost : Bool → List Step → List Bool → Nat
  | ok, s :: ss, w :: ws =>
    ((ok && (s.guess == w)) != s.reply).toNat +
      cost (ok && (s.bit == w)) ss ws
  | _, _, _ => 0

theorem honest (xs : List Step) : cost true xs (draft xs) = 0 := by
  induction xs with
  | nil => rfl
  | cons s ss ih =>
    rcases s with ⟨g,r⟩
    cases g <;> cases r <;> simp [cost, draft, Step.bit] at ih ⊢ <;> exact ih

theorem unique (xs : List Step) (w : List Bool) (size : w.length = xs.length)
    (free : cost true xs w = 0) : w = draft xs := by
  induction xs generalizing w with
  | nil => simpa [draft] using size
  | cons s ss ih =>
    cases w with
    | nil => simp at size
    | cons b bs =>
      simp only [List.length_cons, Nat.succ.injEq] at size
      have e : b = s.bit := by
        rcases s with ⟨g,r⟩
        cases g <;> cases r <;> cases b <;> simp [cost, Step.bit] at free ⊢ <;> omega
      subst b
      simp only [cost, beq_self_eq_true, Bool.and_true] at free
      exact congrArg (s.bit :: ·) (ih bs size (by omega))

-- Flip just the final draft bit. Every earlier answer remains true.
theorem neighbour (xs : List Step) (pos : 0 < xs.length) :
    ∃ w, w.length = xs.length ∧ w ≠ draft xs ∧ cost true xs w = 1 := by
  induction xs with
  | nil => simp at pos
  | cons s ss ih =>
    cases ss with
    | nil =>
      refine ⟨[!s.bit], rfl, ?_, ?_⟩ <;> rcases s with ⟨g,r⟩ <;>
        cases g <;> cases r <;> decide
    | cons t ts =>
      obtain ⟨w, size, diff, one⟩ := ih (by simp)
      refine ⟨s.bit :: w, by simp [size], ?_, ?_⟩
      · exact fun h => diff (List.cons.inj h).2
      · have eq : (s.guess == s.bit) = s.reply := by
          rcases s with ⟨g,r⟩
          cases g <;> cases r <;> rfl
        rw [cost]
        simp [eq, one]

-- yes and no count the full-word checks. Only their totals matter.
def errors (xs : List Step) (w : List Bool) (yes no : Nat) : Nat :=
  cost true xs w + if w = draft xs then no else yes

def floorErrors (yes no : Nat) := min no (yes+1)

theorem minimum (xs : List Step) (pos : 0 < xs.length) (yes no : Nat) :
    (∀ w, w.length = xs.length → floorErrors yes no ≤ errors xs w yes no) ∧
    (∃ w, w.length = xs.length ∧ errors xs w yes no = floorErrors yes no) := by
  unfold errors floorErrors
  constructor
  · intro w size
    split
    · omega
    · rename_i diff
      have h : cost true xs w ≠ 0 := fun e => diff (unique xs w size e)
      omega
  · by_cases h : no ≤ yes+1
    · exact ⟨draft xs, by simp [draft], by simp [honest, Nat.min_eq_left h]⟩
    · obtain ⟨w,size,diff,one⟩ := neighbour xs pos
      exact ⟨w, size, by rw [if_neg diff, one]; omega⟩

theorem detects (xs : List Step) (w : List Bool) (size : w.length = xs.length)
    (yes no k : Nat) (checks : yes + no = k)
    (budget : errors xs w yes no ≤ k) :
    (no = 0 ↔ errors xs w yes no = 0) ∧ (no = 0 → w = draft xs) := by
  unfold errors at *
  by_cases h : w = draft xs
  · subst w
    simp [honest]
  · rw [if_neg h] at budget ⊢
    have : cost true xs w ≠ 0 := fun e => h (unique xs w size e)
    omega

theorem coherent (xs : List Step) (pos : 0 < xs.length) (k : Nat) :
    errors xs (draft xs) k 0 = 0 ∧
    ∃ w, w.length = xs.length ∧ w ≠ draft xs ∧ errors xs w k 0 = k+1 := by
  obtain ⟨w,size,diff,one⟩ := neighbour xs pos
  exact ⟨by simp [errors, honest], w, size, diff, by simp [errors, diff, one, Nat.add_comm]⟩

#print axioms minimum
#print axioms detects
#print axioms coherent
end Audit

namespace Audit
-- Post-registration corollary. For each actual reply (data or check)
-- ask whether it was false in BOTH explanations of a flagged transcript.
def sharedDataMistake : Bool → Bool → List Step → List Bool → List Bool → Bool
  | a, b, s :: ss, x :: xs, y :: ys =>
    (((a && (s.guess == x)) != s.reply) && ((b && (s.guess == y)) != s.reply)) ||
    sharedDataMistake (a && (s.bit == x)) (b && (s.bit == y)) ss xs ys
  | _, _, _, _, _ => false

theorem noSharedData (xs : List Step) (w : List Bool) (ok : Bool) :
    sharedDataMistake true ok xs (draft xs) w = false := by
  induction xs generalizing w ok with
  | nil => rfl
  | cons s ss ih =>
    cases w with
    | nil => rfl
    | cons b bs =>
      have eq : (s.guess == s.bit) = s.reply := by
        rcases s with ⟨g,r⟩
        cases g <;> cases r <;> rfl
      change sharedDataMistake true ok (s :: ss) (s.bit :: draft ss) (b :: bs) = false
      rw [sharedDataMistake]
      simp [eq, ih]

def checkError (xs : List Step) (w : List Bool) (r : Bool) : Bool :=
  decide (w = draft xs) != r

theorem noForcedCulprit (xs : List Step) (pos : 0 < xs.length)
    (yes no : Nat) (two : yes + no = 2) (flag : 0 < no) :
    ∃ w, w.length = xs.length ∧ w ≠ draft xs ∧
      ((errors xs (draft xs) yes no = 1 ∧ errors xs w yes no = 2) ∨
       (errors xs (draft xs) yes no = 2 ∧ errors xs w yes no = 1)) ∧
      sharedDataMistake true true xs (draft xs) w = false ∧
      (∀ r, (checkError xs (draft xs) r && checkError xs w r) = false) := by
  obtain ⟨w, size, diff, one⟩ := neighbour xs pos
  refine ⟨w, size, diff, ?_, noSharedData xs w true, ?_⟩
  · simp [errors, diff, honest, one]
    omega
  · intro r
    cases r <;> simp [checkError, diff]

#print axioms noForcedCulprit
end Audit
