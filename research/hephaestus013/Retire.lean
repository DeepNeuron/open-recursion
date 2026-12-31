import Std

/-!
A binary terminal action. Entries are the advantages of keeping over
switching. Repeat entries for rational weights after scaling. Every
listed world has positive weight. No further use for the observations.
-/
namespace Retire

def upside (xs : List Int) := (xs.map (fun x => max x 0)).sum
def downside (xs : List Int) := (xs.map (fun x => max (-x) 0)).sum
def baseline (xs : List Int) := max xs.sum 0
def freeValue (xs : List Int) := upside xs - baseline xs

theorem decomposition (xs : List Int) :
    xs.sum = upside xs - downside xs ∧ 0 ≤ upside xs ∧ 0 ≤ downside xs := by
  induction xs with
  | nil => simp [upside, downside]
  | cons x xs ih =>
    simp only [upside, downside, List.map_cons, List.sum_cons] at *
    omega

theorem value (xs : List Int) : freeValue xs = min (upside xs) (downside xs) := by
  have e := decomposition xs
  unfold freeValue baseline
  omega

theorem vanishes (xs : List Int) :
    freeValue xs = 0 ↔ (∀ x ∈ xs, x ≤ 0) ∨ (∀ x ∈ xs, 0 ≤ x) := by
  have zero : (upside xs = 0 ↔ ∀ x ∈ xs, x ≤ 0) ∧
      (downside xs = 0 ↔ ∀ x ∈ xs, 0 ≤ x) := by
    induction xs with
    | nil => simp [upside, downside]
    | cons x xs ih =>
      have pos := decomposition xs
      simp only [List.forall_mem_cons]
      rw [← ih.1, ← ih.2]
      simp only [upside, downside, List.map_cons, List.sum_cons] at *
      omega
  rw [value, ← zero.1, ← zero.2]
  have e := decomposition xs
  omega

-- A possibly adaptive experiment terminates in an action and a
-- nonnegative fee on each world. Pair these with the true advantage.
structure Outcome where
  delta : Int
  keep : Bool
  fee : Nat

def earned (o : Outcome) : Int := (if o.keep then o.delta else 0) - o.fee
def cost (xs : List Outcome) : Int := (xs.map (fun x => (x.fee : Int))).sum

theorem ceiling (xs : List Outcome) :
    (xs.map earned).sum + cost xs ≤ upside (xs.map Outcome.delta) := by
  induction xs with
  | nil => simp [upside, cost]
  | cons x xs ih =>
    simp only [cost, upside, List.map_cons, List.sum_cons, earned] at *
    split <;> omega

theorem retire (xs : List Outcome)
    (h : freeValue (xs.map Outcome.delta) = 0) (charge : 0 < cost xs) :
    (xs.map earned).sum < baseline (xs.map Outcome.delta) := by
  have upper := ceiling xs
  unfold freeValue at h
  omega

end Retire

#print axioms Retire.value
#print axioms Retire.vanishes
#print axioms Retire.ceiling
#print axioms Retire.retire
