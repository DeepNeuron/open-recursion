import Std

/- Each bit indicates whether two aligned decisions differ. Ordinary decisions
   are unconstrained unless a separate observation channel restricts them. -/
namespace Calibration

def hits : List Bool → Nat
  | [] => 0
  | b :: bs => b.toNat + hits bs

theorem total_le (bs : List Bool) : hits bs ≤ bs.length := by
  induction bs with
  | nil => decide
  | cons b bs ih => cases b <;> simp [hits] <;> omega

theorem fill (n t : Nat) (le : t ≤ n) :
    ∃ xs : List Bool, xs.length = n ∧ hits xs = t := by
  induction n generalizing t with
  | zero => exact ⟨[], rfl, by simp [hits, Nat.eq_zero_of_le_zero le]⟩
  | succ n ih =>
    obtain ⟨xs, hl, ht⟩ := ih (t-1) (by omega)
    exact ⟨decide (0 < t) :: xs, by simp [hl], by
      cases t <;> simp [hits, ht] <;> omega⟩

/-- The experimenter chooses any level, query and branch. All calls are
    recognized. The public response policy can depend on the experiment level.
    A fixed seed and public history can also be included in the query. -/
structure World where
  publicAnswer : Nat → Nat → Bool
  changes : List Bool

inductive Test where
  | finish (claimedUpper : Nat)
  | ask (level query : Nat) (next : Bool → Test)

def run (w : World) : Test → Nat
  | .finish k => k
  | .ask l q next => run w (next (w.publicAnswer l q))

theorem same_result {w v : World} (e : w.publicAnswer = v.publicAnswer)
    (t : Test) : run w t = run v t := by
  induction t with
  | finish => rfl
  | ask l q next ih => simp only [run, e, ih]

theorem any_count (w : World) (k : Nat) (le : k ≤ w.changes.length) :
    ∃ v : World, v.changes.length = w.changes.length ∧ hits v.changes = k ∧
      ∀ t : Test, run w t = run v t := by
  obtain ⟨xs, hl, ht⟩ := fill _ _ le
  exact ⟨⟨w.publicAnswer, xs⟩, hl, ht, fun t => same_result (w := w) (v := ⟨w.publicAnswer, xs⟩) rfl t⟩

theorem no_nontrivial_cap (n : Nat) (t : Test)
    (sound : ∀ v : World, v.changes.length = n → hits v.changes ≤ run v t)
    (w : World) (size : w.changes.length = n) : n ≤ run w t := by
  obtain ⟨v, hl, ht, eq⟩ := any_count w n (by omega)
  rw [eq t, ← ht]
  exact sound v (hl.trans size)

/-- Cost in changed comparison flags. Length equality is required separately. -/
def errors : List Bool → List Bool → Nat
  | b :: bs, a :: as' => (b != a).toNat + errors bs as'
  | _, _ => 0

theorem cost (xs ys : List Bool) (hl : ys.length = xs.length) :
    hits xs ≤ hits ys + errors xs ys ∧ hits ys ≤ hits xs + errors xs ys := by
  induction xs generalizing ys with
  | nil => simp at hl; subst ys; decide
  | cons x xs ih =>
    cases ys with
    | nil => simp at hl
    | cons y ys =>
      have := ih ys (by simpa using hl)
      cases x <;> cases y <;> simp [hits, errors] <;> omega

/-- Correct exactly the minimum number of flags to reach t changes. -/
theorem correct (xs : List Bool) (t : Nat) (ok : t ≤ xs.length) :
    ∃ ys : List Bool, ys.length = xs.length ∧ hits ys = t ∧
      errors xs ys = (hits xs - t) + (t - hits xs) := by
  induction xs generalizing t with
  | nil => exact ⟨[], rfl, by simp at ok; simp [hits, ok], by simp at ok; simp [errors, hits, ok]⟩
  | cons x xs ih =>
    simp only [List.length_cons] at ok
    have h := total_le xs
    cases x with
    | false =>
      by_cases small : t ≤ xs.length
      · obtain ⟨ys, hl, ht, he⟩ := ih t small
        exact ⟨false :: ys, by simp [hl], by simp [hits, ht], by simp [errors, hits, he]⟩
      · obtain ⟨ys, hl, ht, he⟩ := ih (t-1) (by omega)
        exact ⟨true :: ys, by simp [hl], by simp [hits, ht]; omega, by simp [errors, hits, he]; omega⟩
    | true =>
      obtain ⟨ys, hl, ht, he⟩ := ih (t-1) (by omega)
      exact ⟨decide (0 < t) :: ys, by simp [hl],
        by cases t <;> simp [hits, ht] <;> omega,
        by cases t <;> simp [errors, hits, he] <;> omega⟩

/-- The reported flags come first, followed by u unknown positions. -/
def Possible (xs : List Bool) (u c k : Nat) : Prop :=
  ∃ ys zs : List Bool, ys.length = xs.length ∧ zs.length = u ∧
    errors xs ys ≤ c ∧ hits ys + hits zs = k

theorem sharp (xs : List Bool) (u c k : Nat) :
    Possible xs u c k ↔
    hits xs - c ≤ k ∧ k ≤ u + min xs.length (hits xs + c) := by
  constructor
  · rintro ⟨ys,zs,hl,hz,he,eq⟩
    have := cost xs ys hl
    have := total_le ys
    have := total_le zs
    omega
  · rintro ⟨lo,hi⟩
    let t := min k (min xs.length (hits xs + c))
    have ht : t ≤ xs.length := by unfold t; omega
    obtain ⟨ys,hy,hv,he⟩ := correct xs t ht
    obtain ⟨zs,hz,hw⟩ := fill u (k-t) (by unfold t; omega)
    have := total_le xs
    exact ⟨ys,zs,hy,hz,by unfold t at *; omega, by unfold t at *; omega⟩

/-- To certify a proposed upper limit b one needs at least N-b
    agreements after deducting the possible corrupted matches. -/
theorem sufficient_agreements_iff (xs : List Bool) (u c b : Nat) :
    (∀ k, Possible xs u c k → k ≤ b) ↔
    xs.length + u - b ≤ xs.length - hits xs - c := by
  have := total_le xs
  constructor
  · intro h
    have ub := h (u + min xs.length (hits xs + c)) ((sharp ..).mpr (by omega))
    omega
  · intro h k hk
    have := (sharp ..).mp hk
    omega

/-- Agreement of marginal hold counts does not identify paired changes. -/
theorem unpaired :
    hits [true,false] = hits [false,true] ∧
    errors [true,false] [true,false] = 0 ∧ errors [true,false] [false,true] = 2 := by decide

end Calibration

#print axioms Calibration.fill
#print axioms Calibration.same_result
#print axioms Calibration.any_count
#print axioms Calibration.no_nontrivial_cap
#print axioms Calibration.cost
#print axioms Calibration.correct
#print axioms Calibration.sharp
#print axioms Calibration.sufficient_agreements_iff
#print axioms Calibration.unpaired
