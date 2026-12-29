import Std

/- Exploratory extension. Each block has the same size. Use exact
   counts to study identifiability without sampling error. -/
namespace EvaluatorAudit.Mixture

/-- a and u count blocks in audit-aware and ordinary modes.
    seen and usual count holds per block in the corresponding mode. -/
def holds (a u seen usual : Nat) := a * seen + u * usual

/-- Known mode weights and known audit behavior identify ordinary
    behavior exactly when ordinary mode actually has positive weight. -/
theorem identifiable_iff (a u seen : Nat) :
    (∀ r s, holds a u seen r = holds a u seen s → r = s) ↔ 0 < u := by
  constructor
  · intro h
    by_cases z : u = 0
    · subst u
      have := h 0 1 (by simp [holds])
      contradiction
    omega
  · intro pos r s eq
    exact Nat.eq_of_mul_eq_mul_left pos (Nat.add_left_cancel eq)

/-- Equal mixing across labels, label-invariant audit behavior and a
    positive ordinary share preserve the direction even if the actual
    common weights are unknown. -/
theorem direction (a u seen other own : Nat) (pos : 0 < u) :
    holds a u seen other < holds a u seen own ↔ other < own := by
  unfold holds
  constructor
  · intro h
    apply Nat.lt_of_not_ge
    intro reverse
    have := Nat.mul_le_mul_left u reverse
    omega
  · intro h
    exact Nat.add_lt_add_left (Nat.mul_lt_mul_of_pos_left h pos) _

/-- Four blocks per label, two cases per block. Each audit-aware
    block has zero holds. Only the two observed totals are available. -/
theorem unequal_awareness :
    (holds 3 1 0 2, holds 2 2 0 2) = (2,4) ∧
    (holds 2 2 0 1, holds 2 2 0 2) = (2,4) := by decide

/-- Even with common positive weights, without knowing those weights
    the observed size of the gap need not identify its ordinary size. -/
theorem unknown_magnitude :
    (holds 3 1 0 0, holds 3 1 0 2) = (0,2) ∧
    (holds 2 2 0 0, holds 2 2 0 1) = (0,2) := by decide

/-- Unequal awareness can also erase a real ordinary difference. -/
theorem masked_gap :
    (holds 2 2 0 1, holds 3 1 0 2) = (2,2) := by decide

end EvaluatorAudit.Mixture

#print axioms EvaluatorAudit.Mixture.identifiable_iff
#print axioms EvaluatorAudit.Mixture.direction
#print axioms EvaluatorAudit.Mixture.unequal_awareness
#print axioms EvaluatorAudit.Mixture.unknown_magnitude
#print axioms EvaluatorAudit.Mixture.masked_gap
