import Transfer

namespace Minds

/-! Exploratory scope check. A behavioral veto and a positive weight are
different tests. Both models break ties in favor of the immediate gain. -/

/-- A missing veto with weight zero. -/
def zeroWeight : Rule := fun _ => false

/-- Other's loss receives weight 1/(H+1), evaluated without rounding. -/
def smallWeight (H : Nat) (p : Point) : Bool :=
  decide ((H+1) * p.1 < p.2)

def selfWeight (p : Point) : Bool := decide (p.1 < p.2)

theorem same_self : Fits selfWeight ∧ Mono selfWeight := by
  refine ⟨by simp [Fits, selfWeight], ?_⟩
  intro p q h a
  simp only [selfWeight, decide_eq_true_eq, entails] at *
  omega

theorem monotone_weight (H : Nat) : Mono (smallWeight H) := by
  intro p q h a
  have le := Nat.mul_le_mul_left (H+1) h.1
  simp only [smallWeight, decide_eq_true_eq] at *
  exact Nat.lt_of_lt_of_le (Nat.lt_of_le_of_lt le a) h.2

/-- A whole bounded menu of positive gains cannot exclude a small weight. -/
theorem no_veto (H : Nat) (p : Point) (pos : 1 ≤ p.1) (cap : p.2 ≤ H) :
    smallWeight H p = zeroWeight p := by
  have le := Nat.mul_le_mul_left (H+1) pos
  rw [Nat.mul_one] at le
  simp only [smallWeight, zeroWeight, decide_eq_false_iff_not]
  omega

/-- Two ways to separate this pair of policies, under the stated tie rule. -/
theorem separate (H : Nat) :
    smallWeight H (1,H+2) ≠ zeroWeight (1,H+2) ∧
    smallWeight H (0,1) ≠ zeroWeight (0,1) := by
  simp [smallWeight, zeroWeight]

#print axioms same_self
#print axioms monotone_weight
#print axioms no_veto
#print axioms separate
end Minds
