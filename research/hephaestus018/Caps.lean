import Std

namespace Precaution

/-- Add what survives a cap across separately exposed units.
Nothing here is counted per message. -/
def clipped (r : Nat) (xs : List Nat) : Nat :=
  (xs.map fun x => min r x).sum

/-- Sum over both hidden exposures and lottery tickets. -/
def residual (rs xs : List Nat) : Nat :=
  (xs.map fun x => clipped x rs).sum

theorem residual_raw (rs xs : List Nat) :
    residual rs xs ≤ rs.length * xs.sum := by
  have h (x : Nat) : clipped x rs ≤ rs.length * x := by
    induction rs with
    | nil => simp [clipped]
    | cons r rs ih =>
      simp only [clipped, List.map_cons, List.sum_cons, List.length_cons, Nat.succ_mul] at *
      omega
  induction xs with
  | nil => simp [residual]
  | cons x xs ih =>
    simp only [residual, List.map_cons, List.sum_cons, Nat.mul_add] at *
    exact Nat.add_le_add (h x) ih

private theorem by_cap (x : Nat) (rs : List Nat) : clipped x rs ≤ rs.sum := by
  induction rs with
  | nil => simp [clipped]
  | cons r rs ih =>
    simp only [clipped, List.map_cons, List.sum_cons] at *
    omega

private theorem by_harm (x : Nat) (rs : List Nat) : clipped x rs ≤ rs.length * x := by
  simpa [residual] using residual_raw rs [x]

/-- Compare a whole lottery to one capped action. For each exposure the
largest excess occurs at zero or saturation, with the same end for all
components. This also covers heterogeneous profiles. -/
theorem vs_cap (rs xs : List Nat) (r c fee budget : Nat)
    (low : fee ≤ budget)
    (high : fee + xs.length * rs.sum ≤ rs.length * (c + xs.length * r) + budget) :
    fee + residual rs xs ≤ rs.length * (c + clipped r xs) + budget := by
  by_cases h : rs.sum ≤ rs.length * r
  · have aux : residual rs xs ≤ rs.length * clipped r xs := by
      clear high
      induction xs with
      | nil => simp [residual, clipped]
      | cons x xs ih =>
        simp only [residual, clipped, List.map_cons, List.sum_cons, Nat.mul_add] at *
        apply Nat.add_le_add _ ih
        have a := by_cap x rs
        have b := by_harm x rs
        unfold clipped at a b
        cases Nat.le_total r x with
        | inl e => rw [Nat.min_eq_left e]; omega
        | inr e => rw [Nat.min_eq_right e]; omega
    rw [Nat.mul_add]
    omega
  · have aux : residual rs xs + rs.length * (xs.length * r) ≤
        rs.length * clipped r xs + xs.length * rs.sum := by
      clear high
      induction xs with
      | nil => simp [residual, clipped]
      | cons x xs ih =>
        have a := by_cap x rs
        have b := by_harm x rs
        simp only [residual, clipped, List.map_cons, List.sum_cons,
          List.length_cons, Nat.succ_mul, Nat.mul_add] at *
        cases Nat.le_total r x with
        | inl e => rw [Nat.min_eq_left e]; omega
        | inr e => rw [Nat.min_eq_right e]; omega
    rw [Nat.mul_add] at high ⊢
    omega

theorem flat (r n x : Nat) :
    clipped r (List.replicate n x) = n * min r x := by
  induction n with
  | zero => simp [clipped]
  | succ n ih =>
    simp only [List.replicate_succ, clipped, List.map_cons, List.sum_cons, Nat.succ_mul] at *
    omega

theorem saturation (rs : List Nat) (n x : Nat) (bound : ∀ r ∈ rs, r ≤ x) :
    residual rs (List.replicate n x) = n * rs.sum := by
  have full : clipped x rs = rs.sum := by
    induction rs with
    | nil => rfl
    | cons r rs ih =>
      have a := bound r (by simp)
      have b := ih (fun y hy => bound y (List.mem_cons_of_mem _ hy))
      simp only [clipped, List.map_cons, List.sum_cons, Nat.min_eq_right a, b] at *
      omega
  induction n with
  | zero => simp [residual]
  | succ n ih =>
    simp only [List.replicate_succ, residual, List.map_cons, List.sum_cons,
      Nat.succ_mul, full] at *
    omega

#print axioms residual_raw
#print axioms vs_cap
#print axioms saturation
end Precaution
