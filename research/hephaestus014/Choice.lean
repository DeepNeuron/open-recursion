import Std

namespace Choice

variable {α : Type}

/-- The full transcript can include repeated and adaptively chosen offers. -/
def accepts (permit : α → Bool) (cost : α → Nat) (x : α) (p : Nat) : Prop :=
  permit x = true ∧ cost x < p

private theorem bound (log : List (α × Nat)) :
    ∃ m : Nat, ∀ e ∈ log, e.2 ≤ m := by
  induction log with
  | nil => exact ⟨0, by simp⟩
  | cons e es ih =>
    obtain ⟨m, hm⟩ := ih
    refine ⟨max e.2 m, ?_⟩
    intro a ha
    rcases List.mem_cons.mp ha with h | h
    · subst a; exact Nat.le_max_left _ _
    · exact Nat.le_trans (hm a h) (Nat.le_max_right _ _)

/-- With no known ceiling, one finite cost function fits every response
in this finite log and accepts every bundle at some higher price. -/
theorem finite_mimic (log : List (α × Nat)) (permit : α → Bool) (cost : α → Nat) :
    ∃ soft : α → Nat,
      (∀ e ∈ log, accepts permit cost e.1 e.2 ↔ soft e.1 < e.2) ∧
      (∀ x, ∃ p, soft x < p) := by
  obtain ⟨m, hm⟩ := bound log
  refine ⟨fun x => if permit x then cost x else m, ?_, fun x => ⟨_, Nat.lt_succ_self _⟩⟩
  intro e he
  cases h : permit e.1 with
  | true => simp [accepts, h]
  | false => simp [accepts, h, Nat.not_lt.mpr (hm e he)]

/-- The comparison is uniformly diagnostic exactly above the ceiling.
At equality even a permitted bundle may be refused. -/
theorem sharp (cap price : Nat) :
    (∀ (allowed : Bool) (cost : Nat), cost ≤ cap →
      ((allowed = true ∧ cost < price) ↔ allowed = true)) ↔ cap < price := by
  constructor
  · intro h
    exact ((h true cap (Nat.le_refl _)).mpr rfl).2
  · intro h a c hc
    exact ⟨And.left, fun ha => ⟨ha, Nat.lt_of_le_of_lt hc h⟩⟩

/-- A single acceptance at any price contradicts a permanent veto. -/
theorem reveals {permit : α → Bool} {cost : α → Nat} {x : α} {p : Nat}
    (h : accepts permit cost x p) : permit x = true := h.1

#print axioms finite_mimic
#print axioms sharp
#print axioms reveals
end Choice
