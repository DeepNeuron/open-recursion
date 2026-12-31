import Std

namespace ValueTraces

/-- At one fixed source deletion, each known actor permits only Y,
    only X, or either. Inconsistent deletions are excluded first. -/
inductive Vote where
  | onlyY | onlyX | either
  deriving DecidableEq

def low : List Vote → Nat
  | [] => 0
  | .onlyX :: rest => low rest + 1
  | _ :: rest => low rest

def high : List Vote → Nat
  | [] => 0
  | .onlyY :: rest => high rest
  | _ :: rest => high rest + 1

/-- Within one deletion the remaining actors' rankings may be realized
    independently. The same deletion must apply to the whole list. -/
def Can : List Vote → Nat → Prop
  | [], n => n = 0
  | .onlyY :: rest, n => Can rest n
  | .onlyX :: rest, n => ∃ m, Can rest m ∧ n = m + 1
  | .either :: rest, n => Can rest n ∨ ∃ m, Can rest m ∧ n = m + 1

theorem ordered (r : List Vote) : low r ≤ high r := by
  induction r with
  | nil => exact Nat.le_refl 0
  | cons a t ih => cases a <;> simp only [low, high] <;> omega

theorem interval (r : List Vote) (n : Nat) :
    Can r n ↔ low r ≤ n ∧ n ≤ high r := by
  induction r generalizing n with
  | nil => simp [Can,low,high]
  | cons a r ih =>
    cases a with
    | onlyY => exact ih n
    | onlyX =>
      simp only [Can,low,high,ih]
      constructor
      · rintro ⟨m,_,_⟩; omega
      · intro h; exact ⟨n-1, by omega⟩
    | either =>
      simp only [Can,low,high,ih]
      constructor
      · rintro (h|⟨m,_,_⟩) <;> omega
      · intro h
        by_cases z : n ≤ high r
        · exact Or.inl (by omega)
        · have := ordered r
          exact Or.inr ⟨n-1,by omega⟩

/-- Pool possible counts only after applying a common source scenario. -/
theorem union_counts (scenarios : List (List Vote)) (n : Nat) :
    (∃ r ∈ scenarios, Can r n) ↔
      ∃ r ∈ scenarios, low r ≤ n ∧ n ≤ high r := by
  simp only [interval]

def unobserved (m : Nat) := List.replicate m Vote.either

/-- Sharp population bounds when some histories left no usable evidence. -/
theorem missing (r : List Vote) (m n : Nat) :
    Can (unobserved m ++ r) n ↔ low r ≤ n ∧ n ≤ high r + m := by
  have h (k : Nat) : low (unobserved k ++ r) = low r ∧
      high (unobserved k ++ r) = high r + k := by
    induction k with
    | zero => simp [unobserved]
    | succ k ih =>
      unfold unobserved at *
      simp only [List.replicate_succ,List.cons_append,low,high,ih.1,ih.2]
      exact ⟨trivial, rfl⟩
  rw [interval,(h m).1,(h m).2]

/-- Three complete archives report a different dissenter each.
    At most two whole archives are bad, hence one must be accurate. -/
def reports (g i : Fin 3) := i != g
def backsX (report : Fin 3 → Bool) :=
  (report 0).toNat + (report 1).toNat + (report 2).toNat

theorem fixed_majority (actual : Fin 3 → Bool)
    (survivor : ∃ g, ∀ i, actual i = reports g i) : backsX actual = 2 := by
  obtain ⟨g,h⟩ := survivor
  rw [funext h]
  exact (by decide : ∀ k : Fin 3, backsX (reports k) = 2) g

theorem no_named_vote (i : Fin 3) :
    (∃ g, reports g i = false) ∧ (∃ g, reports g i = true) := by
  have h : ∀ j : Fin 3, reports (j+1) j = true := by decide
  exact ⟨⟨i, by simp [reports]⟩,⟨i+1, h i⟩⟩

theorem gap (n : Nat) :
    (Can [.onlyY,.onlyY] n ∨ Can [.onlyX,.onlyX] n) ↔ n = 0 ∨ n = 2 := by
  simp only [interval,low,high]
  omega

end ValueTraces
