import Packing

namespace MoralAttention.Weighted

/-- Each list entry is a distinct possible urgent identity, encoded by
its cost minus one. A permutation witnesses a partition of occurrences,
so equal prices do not collapse distinct subjects. -/
inductive Cover : Nat → List Nat → Prop
  | buy {b xs} (h : price xs ≤ b) : Cover b xs
  | ask {b xs l r} (split : xs.Perm (l ++ r))
      (left : Cover b l) (right : Cover b r) : Cover (b+1) xs

theorem necessary {b xs} (p : Cover b xs) : mass xs ≤ 2^b := by
  induction p with
  | buy h => exact Nat.le_trans (grouped _) (Nat.pow_le_pow_right (by decide) h)
  | ask split _ _ l r =>
    rw [perm_mass split, append_mass, Nat.pow_succ]; omega

private theorem member {i : Nat} {xs : List Nat} (h : i ∈ xs) :
    units i ≤ mass xs := by
  induction xs with
  | nil => contradiction
  | cons x xs ih =>
    rw [mass]
    rcases List.mem_cons.mp h with e | e
    · subst i; omega
    · have := ih e; omega

theorem sufficient (b : Nat) (xs : List Nat) (h : mass xs ≤ 2^b) : Cover b xs := by
  induction b generalizing xs with
  | zero =>
    cases xs with
    | nil => exact .buy (by decide)
    | cons x xs => rw [mass, Nat.pow_zero] at h; have := positive x; omega
  | succ b ih =>
    match xs with
    | [] => exact .buy (Nat.zero_le _)
    | [x] =>
      simp [mass, units] at h
      apply Cover.buy
      have le : x+1 ≤ b+1 := by
        apply Nat.le_of_not_lt
        intro bad
        have := (Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).mpr
          (show b+1 < x+1 by omega)
        omega
      simpa [price] using le
    | x::y::ys =>
      have small (i : Nat) (hi : i ∈ x::y::ys) : i+1 ≤ b := by
        have lt : units i < mass (x::y::ys) := by
          rw [mass]
          rcases List.mem_cons.mp hi with e | e
          · subst i; rw [mass]; have := positive y; omega
          · have := member e; have := positive x; omega
        have := (Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).mp
          (show 2^(i+1) < 2^(b+1) from Nat.lt_of_lt_of_le lt h)
        omega
      obtain ⟨l,r,p,u,v⟩ := divide _ b small h
      exact .ask p (ih l u) (ih r v)

theorem capacity (b : Nat) (xs : List Nat) :
    Cover b xs ↔ mass xs ≤ 2^b := ⟨necessary,sufficient b xs⟩

/-- Exact test for a proposed first question. -/
theorem first (b : Nat) (l r : List Nat) :
    Cover b l ∧ Cover b r ↔ mass l ≤ 2^b ∧ mass r ≤ 2^b := by
  rw [capacity, capacity]

/-- With costs (2,1,1), direct allocation fails. The answer cell
containing the expensive subject cannot include any other subject. -/
theorem isolate (others : List Nat) (h : Cover 2 (1::others)) : others = [] := by
  have u := necessary h
  cases others with
  | nil => rfl
  | cons x xs =>
    rw [mass, mass] at u
    have := positive x
    have e : units 1 = 4 := rfl
    omega

theorem example_costs :
    Cover 3 [0,0,0] ∧ price [0,0,0] ≤ 3 ∧
    3 < price [1,0,0] ∧ Cover 2 [1] ∧ Cover 2 [0,0] ∧ ¬ Cover 2 [1,0,0] := by
  simp only [capacity]
  decide

#print axioms necessary
#print axioms sufficient
#print axioms capacity
#print axioms first
#print axioms isolate
#print axioms example_costs
end MoralAttention.Weighted
