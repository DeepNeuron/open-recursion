import Menu

namespace Precaution
open Action

/-- Two supporting lines bound every lottery, including mixtures that
the pairwise search never visits. -/
theorem supporting (p : Plan) :
    68 * p.length ≤ 10 * fees p + 3 * caps p ∧
    72 * p.length ≤ 6 * fees p + 7 * caps p := by
  induction p with
  | nil => simp [fees, caps]
  | cons a p ih =>
    have h : 68 ≤ 10 * fee a + 3 * cap a ∧ 72 ≤ 6 * fee a + 7 * cap a := by
      cases a <;> decide
    simp only [fees, caps, List.map_cons, List.sum_cons, List.length_cons] at *
    omega

theorem one_lower (p : Plan) (b : Nat) (h : Covers 1 p b) :
    7 * p.length ≤ 2 * b := by
  obtain ⟨lo, hi⟩ := (sharp 1 (by decide) p b).mp h
  have sup := (supporting p).1
  simp only [oracle, if_true, Nat.one_mul] at hi
  omega

theorem one_attained : Covers 1 [light, strong] 7 := by
  rw [sharp 1 (by decide)]
  unfold Endpoints
  decide

/-- Expected worst regret is at least 12 - 14/n for n ≥ 2. -/
theorem many_lower (n : Nat) (hn : 2 ≤ n) (p : Plan) (b : Nat)
    (h : Covers n p b) : 12 * (n * p.length) ≤ n * b + 14 * p.length := by
  obtain ⟨lo, hi⟩ := (sharp n (by omega) p b).mp h
  rw [oracle, if_neg (by omega)] at hi
  have sup := Nat.mul_le_mul_left n (supporting p).2
  rw [Nat.mul_left_comm n 72, Nat.mul_add, Nat.mul_left_comm n 6,
      Nat.mul_left_comm n 7] at sup
  have spare := Nat.mul_le_mul_left (6 * n - 7) lo
  have toFees (x : Nat) : (6 * n - 7) * x + 7 * x = 6 * (n * x) := by
    rw [← Nat.add_mul, Nat.sub_add_cancel (by omega), Nat.mul_assoc]
  have f := toFees (fees p)
  have q := toFees b
  omega

def plan (k : Nat) : Plan := strong :: strong :: List.replicate k stop

theorem figures (k : Nat) :
    (plan k).length = k+2 ∧ fees (plan k) = 12 * k + 10 ∧ caps (plan k) = 12 := by
  have aux : fees (List.replicate k stop) = 12 * k ∧ caps (List.replicate k stop) = 0 := by
    induction k with
    | zero => decide
    | succ k ih =>
      simp only [fees, caps, List.replicate_succ, List.map_cons, List.sum_cons,
        fee, cap] at *
      omega
  simp only [fees, caps, plan, List.map_cons, List.sum_cons, List.length_cons,
    List.length_replicate, fee, cap] at *
  exact ⟨trivial, by omega, by omega⟩

theorem many_attained (k : Nat) : Covers (k+2) (plan k) (12*k+10) := by
  rw [sharp (k+2) (by omega)]
  obtain ⟨sz, f, c⟩ := figures k
  unfold Endpoints
  rw [f, c, sz, oracle, if_neg (by omega)]
  omega

def pureValue (n : Nat) := if n = 1 then 4 else if n = 2 then 5 else
  if n ≤ 4 then 9 else 12

def pureBest (n : Nat) (a : Action) : Prop :=
  (n = 1 ∧ a = medium) ∨ (n = 2 ∧ a = strong) ∨
  (3 ≤ n ∧ n ≤ 5 ∧ a = sealed) ∨ (5 ≤ n ∧ a = stop)

theorem deterministic (n : Nat) (hn : 1 ≤ n) (a : Action) :
    (Covers n [a] (pureValue n) ↔ pureBest n a) ∧
    ∀ b, Covers n [a] b → pureValue n ≤ b := by
  simp only [sharp n hn, Endpoints, fees, caps, List.map_cons, List.map_nil, List.sum_cons,
    List.sum_nil, List.length_singleton, Nat.add_zero, Nat.one_mul]
  cases a <;> simp [pureValue, pureBest, fee, cap, oracle] <;> (repeat' split) <;> constructor <;> intros <;> omega

#print axioms supporting
#print axioms one_lower
#print axioms one_attained
#print axioms many_lower
#print axioms figures
#print axioms many_attained
#print axioms deterministic
end Precaution
