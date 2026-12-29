import Std

namespace Conflict

/-- Count entries into each destination, excluding the initial state. -/
def entries (dest : Bool) : Bool → List Bool → Nat
  | _, [] => 0
  | x, y :: ys => (if x != y && y == dest then 1 else 0) + entries dest y ys

theorem balance (x : Bool) (ys : List Bool) :
    x.toNat + entries true x ys = (ys.getLastD x).toNat + entries false x ys := by
  induction ys generalizing x with
  | nil => simp [entries]
  | cons a l ih =>
    have step := ih a
    have last : (a :: l).getLastD x = l.getLastD a := by cases l <;> rfl
    rw [last]
    cases x <;> cases a <;> simp [entries] at * <;> omega

/-- A blocked interval and an active one can leave the same public trace.
    Known active, waiting and unclassified time must be disjoint. -/
def Compatible (elapsed active waiting thinking : Nat) :=
  ∃ hidden idle, elapsed = active + waiting + hidden + idle ∧ thinking = active + hidden

theorem elapsed_bound (elapsed active waiting thinking : Nat) :
    Compatible elapsed active waiting thinking ↔
    active ≤ thinking ∧ thinking + waiting ≤ elapsed := by
  constructor
  · rintro ⟨u,v,h,e⟩; omega
  · intro h
    exact ⟨thinking - active, elapsed - (thinking + waiting),by omega⟩

theorem unclassified (t : Nat) : Compatible t 0 0 0 ∧ Compatible t 0 0 t := by
  rw [elapsed_bound,elapsed_bound]; omega

end Conflict
