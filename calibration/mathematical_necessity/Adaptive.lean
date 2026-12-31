import Budget

namespace Cave

inductive Tree where
  | leaf (label : Motion)
  | ask (p : Probe) (no yes : Tree)

def depth : Tree → Nat
  | .leaf _ => 0
  | .ask _ l r => 1 + max (depth l) (depth r)

def identify : Tree → Motion → Motion
  | .leaf x, _ => x
  | .ask p l r, x => if blink p x then identify r x else identify l x

/-- Follow the all-dark path. Each probe can account for only two
exceptions. The leaf itself can recognize at most one further effect. -/
def recognized (t : Tree) (m : Motion) : Nat := if identify t m = m then 1 else 0

theorem mono {α : Type} (f g : α → Nat) (xs : List α) (h : ∀ x, f x ≤ g x) :
    total f xs ≤ total g xs := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih => exact Nat.add_le_add (h x) ih

theorem capacity (t : Tree) : total (recognized t) motions ≤ 2 * depth t + 1 := by
  induction t with
  | leaf m =>
    have f : ∀ (i : Slot) (s : Bool), total (recognized (.leaf ⟨i,s⟩)) motions ≤ 1 := by
      decide +kernel
    exact f _ _
  | ask p l r il _ =>
    have h : total (recognized (.ask p l r)) motions ≤
        total (fun m => (if blink p m then 1 else 0) + recognized l m) motions := by
      apply mono
      intro x
      simp only [recognized, identify]
      by_cases e : blink p x = true <;> simp [e]
      split <;> omega
    rw [plus, two] at h
    rw [depth]
    omega

theorem adaptiveMinimum (t : Tree) (correct : ∀ m, identify t m = m) : 5 ≤ depth t := by
  have h := capacity t
  have eq : recognized t = fun _ => 1 := by funext m; simp [recognized, correct]
  rw [eq] at h
  have c : total (fun _ => 1) motions = 10 := rfl
  omega

end Cave
