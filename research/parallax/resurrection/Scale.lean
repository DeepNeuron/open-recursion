import Std

namespace Resurrection

/-- Cross multiplication of dyadic jump magnitudes. The analytic
    derivation and the choice of coupling are external hypotheses. -/
def quieter (a b u v j : Nat) :=
  u * b^4 * 2^(j*(60/b)) < v * a^4 * 2^(j*(60/a))

abbrev Index := Fin 6
def val (i : Index) : Nat := 1+i.val

private theorem ordered : ∀ a b : Index,
    val a < val b → 60 / val b ≤ 60 / val a := by decide

private theorem base : ∀ a b u v : Index,
    val a < val b → quieter (val a) (val b) (val u) (val v) 2 := by
  unfold quieter
  decide

/-- A stronger statement than checking j=2,3 numerically. -/
theorem stable (a b u v : Index) (h : val a < val b) (j : Nat) (hj : 2 ≤ j) :
    quieter (val a) (val b) (val u) (val v) j := by
  obtain ⟨k,rfl⟩ := Nat.exists_eq_add_of_le hj
  have large := Nat.mul_lt_mul_of_pos_right (base a b u v h)
    (Nat.pow_pos (n := k*(60/val b)) (by decide : 0 < 2))
  have mono := Nat.pow_le_pow_right (by decide : 0 < 2)
    (Nat.mul_le_mul_left k (ordered a b h))
  unfold quieter
  rw [Nat.add_mul, Nat.add_mul, Nat.pow_add, Nat.pow_add, ← Nat.mul_assoc, ← Nat.mul_assoc]
  exact Nat.lt_of_lt_of_le large (Nat.mul_le_mul_left _ mono)

theorem reversal : quieter 6 5 1 6 1 ∧ quieter 5 6 6 1 2 := by
  unfold quieter
  decide

end Resurrection
