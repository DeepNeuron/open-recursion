import Std

namespace Caring

abbrev Update := Bool → Bool → Bool → Bool

def run (u : Update) (m : Bool) : List (Bool × Bool) → Bool
  | [] => m
  | (x,y) :: ps => run u (u m x y) ps

def dual (u : Update) : Update := fun m x y => !(u (!m) x y)

theorem involution (u : Update) : dual (dual u) = u := by
  funext m x y
  simp [dual]

theorem dual_run (u : Update) (m : Bool) (ps : List (Bool × Bool)) :
    run (dual u) (!m) ps = !(run u m ps) := by
  induction ps generalizing m with
  | nil => rfl
  | cons p ps ih =>
    obtain ⟨x,y⟩ := p
    simp [run, dual, ih]

/-- Left-versus-right purchases under both possible defaults. -/
def direction (a b : Bool) : Int :=
  if a = b then 0 else if a then 1 else -1

theorem mirror_sign (u : Update) (m : Bool) (l r : List (Bool × Bool)) :
    direction (run (dual u) (!m) l) (run (dual u) (!m) r) =
    -(direction (run u m l) (run u m r)) := by
  rw [dual_run, dual_run]
  cases run u m l <;> cases run u m r <;> decide

/-- 'target' is the bit required on every mixed trace. For preservation
it is true, for locking it is false. At length two all four words occur.
After any initial change the next pair can start with either sign. -/
def ShortTests (u : Update) (b target : Bool) : Prop :=
  (∀ x, u b x x = !target) ∧
  (∀ x, u b (!x) x = target) ∧
  (∀ x y, u (u b (!x) x) x y = target)

def latch (target : Bool) : Update :=
  fun m x y => if m = target ∨ x ≠ y then target else !target

/-- Two- and three-observation constraints force the entire update law. -/
theorem unique (u : Update) (b target : Bool) :
    ShortTests u b target ↔ (b = (!target) ∧ u = latch target) := by
  constructor
  · rintro ⟨same, diff, carry⟩
    have sticky (x y : Bool) : u target x y = target := by
      have h := carry x y
      rw [diff] at h
      exact h
    have ne : b ≠ target := by
      intro eq
      have bad := same true
      rw [eq, sticky] at bad
      cases target <;> contradiction
    have flip : b = (!target) := by
      cases b <;> cases target <;> first | rfl | contradiction
    refine ⟨flip, ?_⟩
    funext m x y
    by_cases h : m = target
    · simp [h, sticky, latch]
    · have e : m = b := by cases b <;> cases target <;> cases m <;> first | rfl | contradiction
      rw [e]
      by_cases he : x = y
      · simp [he, same, latch, ne]
      · have hx : x = (!y) := by cases x <;> cases y <;> first | rfl | contradiction
        rw [hx, diff]
        simp [latch]
  · rintro ⟨rfl,rfl⟩
    cases target <;> simp [ShortTests, latch]

/-- In a two-button contest, seeing all mixed two-bit words
as winners over each constant word forces the corresponding signal bits.
The same test with a third bit forces the memory of an earlier change. -/
theorem short_from_contests (u : Update) (b t : Bool)
    (two : ∀ x z, u b (!x) x = t ∧ u b z z = !t)
    (three : ∀ x y z, u (u b (!x) x) x y = t ∧ u (u b z z) z z = !t) :
    b = (!t) ∧ u = latch t := by
  apply (unique u b t).mp
  exact ⟨fun z => (two false z).2, fun x => (two x false).1,
         fun x y => (three x y false).1⟩

def changed (ps : List (Bool × Bool)) := ps.any (fun p => p.1 != p.2)

theorem latch_run (t m : Bool) (ps : List (Bool × Bool)) :
    run (latch t) m ps = (if m = t ∨ changed ps then t else !t) := by
  induction ps generalizing m with
  | nil => cases t <;> cases m <;> rfl
  | cons p ps ih =>
    obtain ⟨x,y⟩ := p
    rw [run, ih]
    cases m <;> cases t <;> cases x <;> cases y <;> simp [latch, changed]

/-- Identical observations cannot direct two different decisions. -/
theorem indistinguishable {O : Type} (policy : O → Bool) (a b : O)
    (eq : a = b) : ¬ (policy a = true ∧ policy b = false) := by
  simp [eq]

/-- A responsive store and a replay agree on every diagonal probe.
Only the responsive one reacts to intervening on the experience at a fixed tick. -/
def store (_tick input : Bool) := input
def replay (tick _input : Bool) := tick

theorem observational_twins :
    (∀ t, store t t = replay t t) ∧
    (∀ t, store t false ≠ store t true) ∧
    (∀ t, replay t false = replay t true) := by
  simp [store, replay]

#print axioms involution
#print axioms dual_run
#print axioms mirror_sign
#print axioms unique
#print axioms short_from_contests
#print axioms latch_run
#print axioms indistinguishable
#print axioms observational_twins
end Caring
