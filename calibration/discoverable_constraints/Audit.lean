import Lower

namespace Cave.Audit

variable {Q : Type}

/-- Race to f+1 identical answers at each row. Trim impossible branches
at the global worst-case budget. Here a and b are thresholds minus one. -/
def race (f : Nat) : Nat → List Q → Nat → Nat → Tree Q
  | _, [], _, _ => .done true
  | 0, _::_, _, _ => .done false
  | k+1, i::is, a, b =>
    .ask i
      (if a = 0 then race f k is f f else race f k (i::is) (a-1) b)
      (if b = 0 then .done false else race f k (i::is) a (b-1))

theorem cap (f k : Nat) (rows : List Q) (a b : Nat) : depth (race f k rows a b) ≤ k := by
  induction k generalizing rows a b with
  | zero => cases rows <;> simp [race,depth]
  | succ k ih =>
    cases rows with
    | nil => simp [race,depth]
    | cons i is =>
      rw [race,depth]
      apply Nat.succ_le_succ
      apply Nat.max_le.mpr
      constructor
      · split <;> apply ih
      · split
        · simp [depth]
        · apply ih

def enough (p : Q → Bool) (f k a b e : Nat) : List Q → Prop
  | [] => True
  | i::is => if p i then e ≤ b ∧ a+1+is.length*(f+1)+e ≤ k
            else e ≤ a ∧ b+1+e ≤ k

theorem start (p : Q → Bool) (f k e : Nat) (left : e ≤ f) (rows : List Q)
    (fuel : rows.length*(f+1)+e ≤ k) : enough p f k f f e rows := by
  cases rows with
  | nil => trivial
  | cons i is =>
    simp only [List.length_cons,Nat.succ_mul] at fuel
    rw [enough]
    split <;> omega

theorem safe (p : Q → Bool) (v : Bool) (f k a b e : Nat) (rows : List Q)
    (goal : answers rows p v) (left : e ≤ f)
    (ready : enough p f k a b e rows) : ok p v (race f k rows a b) e := by
  induction k generalizing rows a b e with
  | zero =>
    cases rows with
    | nil => simp [race,ok]; exact goal.mpr (by simp)
    | cons i is =>
      rw [enough] at ready
      split at ready <;> omega
  | succ k ih =>
    cases rows with
    | nil => simp [race,ok]; exact goal.mpr (by simp)
    | cons i is =>
      rw [race,ok]
      cases h : p i
      · simp only [enough,h,Bool.false_eq_true,if_false] at ready ⊢
        have no : v = false := by
          cases v
          · rfl
          · have := goal.mp rfl i (by simp)
            simp [h] at this
        constructor
        · split
          · simp [ok,no]
          · apply ih _ _ _ _ goal left
            simp only [enough,h,Bool.false_eq_true,if_false]
            omega
        · intro lie
          rw [if_neg (by omega)]
          apply ih _ _ _ _ goal (by omega)
          simp only [enough,h,Bool.false_eq_true,if_false]
          omega
      · simp only [enough,h,if_true] at ready ⊢
        constructor
        · split
          · apply ih _ _ _ _ _ left (start p f k e left is (by omega))
            simpa [answers,h] using goal
          · apply ih _ _ _ _ goal left
            simp only [enough,h,if_true]
            omega
        · intro lie
          rw [if_neg (by omega)]
          apply ih _ _ _ _ goal (by omega)
          simp only [enough,h,if_true]
          omega

def audit (rows : List Q) (f : Nat) := race f (rows.length*(f+1)+f) rows f f

theorem optimum [DecidableEq Q] (rows : List Q) (nd : rows.Nodup)
    (nonempty : rows ≠ []) (f : Nat) :
    solves rows f (audit rows f) ∧ depth (audit rows f) = rows.length*(f+1)+f ∧
      ∀ t, solves rows f t → rows.length*(f+1)+f ≤ depth t := by
  have ok : solves rows f (audit rows f) := by
    intro p v goal
    exact safe p v f _ f f f rows goal (by omega) (start _ _ _ _ (by omega) _ (by omega))
  exact ⟨ok,Nat.le_antisymm (cap _ _ _ _ _) (lower rows nd nonempty f _ ok),
    lower rows nd nonempty f⟩

end Cave.Audit
#print axioms Cave.Audit.optimum
