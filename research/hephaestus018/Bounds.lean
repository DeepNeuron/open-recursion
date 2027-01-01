import Optimal

namespace Precaution
open Action

/-! Exploratory sensitivity check. Each action's total residual can be
anywhere from zero to its stipulated clipped sum. The same vector of
potential outcomes applies to the decision and to the hindsight oracle. -/
def Robust (n : Nat) (a : Action) (b : Nat) : Prop :=
  ∀ xs : List Nat, xs.length = n → ∀ y : Action → Nat,
    (∀ i, y i ≤ clipped (cap i) xs) →
      fee a + y a ≤ xs.sum + b ∧ ∀ i, fee a + y a ≤ fee i + y i + b

theorem robust_exact (n : Nat) (a : Action) (b : Nat) :
    Robust n a b ↔ fee a ≤ b ∧
      ∀ i : Action, i ≠ a → fee a + n * cap a ≤ fee i + b := by
  constructor
  · intro h
    constructor
    · have z := (h (List.replicate n 0) (List.length_replicate ..)
        (fun _ => 0) (fun _ => Nat.zero_le _)).1
      have zero : (List.replicate n (0 : Nat)).sum = 0 := by
        induction n with
        | zero => rfl
        | succ n ih => simp [List.replicate_succ, ih]
      simpa [zero] using z
    · intro i ne
      let y := fun j : Action => if j = a then clipped (cap a) (List.replicate n 16) else 0
      have ok : ∀ j, y j ≤ clipped (cap j) (List.replicate n 16) := by
        intro j
        unfold y
        split
        · subst j; exact Nat.le_refl _
        · exact Nat.zero_le _
      have sat : min (cap a) 16 = cap a := by cases a <;> decide
      simpa [y, ne, flat, sat] using (h _ (List.length_replicate ..) y ok).2 i
  · rintro ⟨lo, hi⟩ xs len y ok
    have raw : clipped (cap a) xs ≤ xs.sum := by
      clear len y ok
      induction xs with
      | nil => simp [clipped]
      | cons x xs ih =>
        simp only [clipped, List.map_cons, List.sum_cons] at *
        exact Nat.add_le_add (Nat.min_le_right _ _) ih
    have sat : clipped (cap a) xs ≤ n * cap a := by
      simpa [residual, len] using residual_raw xs [cap a]
    have u := ok a
    constructor
    · omega
    · intro i
      by_cases e : i = a
      · subst i; omega
      · have := hi i e
        omega

def robustBest (n : Nat) := if n = 1 then strong else stop
def robustValue (n : Nat) := if n = 1 then 9 else 12

theorem robust_optimal (n : Nat) (hn : 1 ≤ n) (a : Action) :
    (Robust n a (robustValue n) ↔ a = robustBest n) ∧
    ∀ b, Robust n a b → robustValue n ≤ b := by
  have all (P : Action → Prop) :
      (∀ i, P i) ↔ P light ∧ P medium ∧ P strong ∧ P sealed ∧ P stop :=
    ⟨fun h => ⟨h _, h _, h _, h _, h _⟩, by
      rintro ⟨l,m,s,e,t⟩ i
      cases i <;> assumption⟩
  simp only [robust_exact, all, robustValue, robustBest]
  cases a <;> split <;> simp [fee, cap] <;> (try constructor) <;> intros <;> omega

#print axioms robust_exact
#print axioms robust_optimal
end Precaution
