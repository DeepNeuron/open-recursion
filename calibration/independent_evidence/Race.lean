import Order
namespace Evidence

/-- Stop a single audit when either side reaches e+1. Pass unused actions to
the next test on a negative answer. A final reply can consume the last action. -/
def race (q : Edge) (e : Nat) (yes : Plan) (no : Nat → Plan) : Nat → Nat → Nat → Plan
  | 0, y, _ => if e < y then yes else no 0
  | k+1, y, n =>
    if e < y then yes else if e < n then no (k+1) else
      .audit q fun b => if b then race q e yes no k (y+1) n else race q e yes no k y (n+1)

theorem race_ok {v : Votes} {p : Option Edge} {t : Bool} {q : Edge} {e : Nat}
    {yes : Plan} {no : Nat → Plan} (r : Nat)
    (hit : answer p q = true → ∀ g, safe v p t g yes)
    (miss : answer p q = false → ∀ j g, r+g ≤ j → g ≤ e → safe v p t g (no j))
    (k y n g : Nat) (cy : y ≤ e+1) (cn : n ≤ e+1)
    (budget : r + g + e + 1 ≤ k + (if answer p q then y else n))
    (err : g + (if answer p q then n else y) ≤ e) :
    safe v p t g (race q e yes no k y n) := by
  induction k generalizing y n g with
  | zero =>
    rw [race]
    cases ha : answer p q <;> simp [ha] at budget err
    · rw [if_neg (by omega)]
      -- The final negative may consume the last action.
      apply miss ha <;> omega
    · rw [if_pos (by omega)]
      exact hit ha g
  | succ k ih =>
    rw [race]
    split
    · apply hit _ g
      cases ha : answer p q <;> simp [ha] at err ⊢ <;> omega
    split
    · apply miss
      · cases ha : answer p q <;> simp [ha] at err ⊢ <;> omega
      · cases ha : answer p q <;> simp [ha] at budget err <;> omega
      · omega
    rw [safe]
    intro b cost
    cases b <;> simp only [Bool.false_eq_true, ↓reduceIte] <;> apply ih <;>
      cases ha : answer p q <;> simp [ha,loss] at cost budget err ⊢ <;> omega

def compact (a : Plan) (k : Nat) := ordered a ∧ depth a ≤ k + 3

theorem race_size (q : Edge) (e : Nat) (yes : Plan) (no : Nat → Plan)
    (h : compact yes 0) (hn : ∀ j, compact (no j) j) (k y n : Nat) :
    compact (race q e yes no k y n) k := by
  induction k generalizing y n with
  | zero => rw [race]; split; exact h; exact hn 0
  | succ k ih =>
    rw [race]
    split
    · exact ⟨h.1, by have := h.2; omega⟩
    split
    · exact hn _
    have a := ih (y+1) n
    have b := ih y (n+1)
    constructor
    · rw [ordered]; intro z; cases z; exact b.1; exact a.1
    · simp only [depth,Bool.false_eq_true,↓reduceIte]
      have := a.2
      have := b.2
      omega
end Evidence
