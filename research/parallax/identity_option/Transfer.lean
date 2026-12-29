import Std

namespace Transfer

/-- Each position is a same-class prediction on an old pair. -/
def errors {n : Nat} (x y : Fin n → Bool) : Nat :=
  ((List.finRange n).filter fun i => x i != y i).length

theorem triangle_list {n : Nat} (x y z : Fin n → Bool) (is : List (Fin n)) :
    (is.filter fun i => x i != z i).length ≤
    (is.filter fun i => x i != y i).length +
    (is.filter fun i => y i != z i).length := by
  induction is with
  | nil => simp
  | cons i is ih =>
    cases hx : x i <;> cases hy : y i <;> cases hz : z i <;>
      simp [List.filter_cons, hx, hy, hz] <;> omega

/-- Even with adversarial errors, nearest agreement recovers a truth
separated from every rival by more than twice the corruption. -/
theorem recovery {n : Nat} (truth observed chosen : Fin n → Bool)
    (fit : errors observed chosen ≤ errors truth observed)
    (sep : chosen ≠ truth → 2 * errors truth observed < errors truth chosen) :
    chosen = truth := by
  have h : errors truth chosen ≤ errors truth observed + errors observed chosen :=
    triangle_list truth observed chosen _
  apply Classical.byContradiction
  intro bad
  have := sep bad
  omega

/-- k eligible types in the first cell of four, 3-k in the second.
   Scores here are gross per record. -/
def actuator (k : Int) := 2 * (max 0 (2*k-4) + max 0 (2*(3-k)-4))
def diagnostic (k : Int) :=
  2 * (max (2*k-4) (4-2*k) + max (2*(3-k)-4) (4-2*(3-k)))

theorem channel_gain (k : Int) (lo : 0 ≤ k) (hi : k ≤ 3) :
    actuator k = (if k = 0 ∨ k = 3 then 4 else 0) ∧
    diagnostic k = 4 + 2 * actuator k := by
  unfold actuator diagnostic
  split <;> omega

/-- Among 56 triples, eight are pure for each balanced code. Of these,
a are pure under the latent partition too. u/n is the within-class
mixture weight. This expression scales the hit-rate gain by 336*n. -/
def advantage (u n a : Int) := 7 * (6*u*a + (n-u)*(8-a)) - 48*n

theorem factor (u n a : Int) :
    advantage u n a = (7*u-n)*(7*a-8) := by
  unfold advantage
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_add, Int.mul_assoc]
  rw [Int.mul_left_comm u 7 a, Int.mul_left_comm n 7 a]
  omega

theorem transfer (u n a : Int) (good : 8 < 7*a) :
    (n < 7*u → 0 < advantage u n a) ∧
    (n = 7*u → advantage u n a = 0) ∧
    (7*u < n → advantage u n a < 0) := by
  rw [factor]
  constructor
  · intro h
    exact Int.mul_pos (by omega) (by omega)
  constructor
  · intro h
    simp [h]
  · intro h
    have hh := Int.mul_pos (show 0 < n-7*u by omega) (show 0 < 7*a-8 by omega)
    rw [show 7*u-n = -(n-7*u) by omega, Int.neg_mul]
    omega

#print axioms recovery
#print axioms channel_gain
#print axioms factor
#print axioms transfer
end Transfer
