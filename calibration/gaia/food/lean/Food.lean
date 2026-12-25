import Std

/-! Abstract teaching invariants, not verification of the Python implementation. -/
namespace GaiaFood

inductive Disposition where
  | blocked | defer | eligibleForReview
  deriving DecidableEq

def disposition (shortfall soilLoss rightsViolation imbalance unknown : Bool)
    (_yield _profit : Nat) : Disposition :=
  if shortfall || soilLoss || rightsViolation || imbalance then .blocked
  else if unknown then .defer else .eligibleForReview

theorem shortfall_noncompensatory (s r b u : Bool) (y p : Nat) :
    disposition true s r b u y p = .blocked := by rfl

theorem soil_loss_noncompensatory (a r b u : Bool) (y p : Nat) :
    disposition a true r b u y p = .blocked := by cases a <;> rfl

theorem rights_noncompensatory (a s b u : Bool) (y p : Nat) :
    disposition a s true b u y p = .blocked := by cases a <;> cases s <;> rfl

theorem imbalance_blocks (a s r u : Bool) (y p : Nat) :
    disposition a s r true u y p = .blocked := by cases a <;> cases s <;> cases r <;> rfl

theorem unknown_not_eligible (a s r b : Bool) (y p : Nat) :
    disposition a s r b true y p ≠ .eligibleForReview := by
  cases a <;> cases s <;> cases r <;> cases b <;> simp [disposition]

def deliveryAdequate (a b na nb : Nat) : Bool := decide (na ≤ a ∧ nb ≤ b)

theorem group_shortfall_not_offset (a b na nb : Nat) (h : b < nb) :
    deliveryAdequate a b na nb = false := by
  simp [deliveryAdequate, Nat.not_le.mpr h]

def balanced (opening inflow outflow closing : Nat) : Prop :=
  opening + inflow = outflow + closing

theorem linked_balance (o i x m j y c : Nat)
    (h₁ : balanced o i x m) (h₂ : balanced m j y c) :
    balanced o (i+j) (x+y) c := by
  unfold balanced at *
  omega

def regeneration (eligible bothPlotsImproved : Bool) := eligible && bothPlotsImproved

theorem blocked_not_regenerative (b : Bool) : regeneration false b = false := by rfl

end GaiaFood
