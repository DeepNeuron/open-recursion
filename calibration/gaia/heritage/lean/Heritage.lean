import Std

/-! Small finite gate lemmas; not a proof of Python or actual cultural rights. -/
namespace GaiaHeritage

inductive Disposition where
  | blocked | defer | eligibleForReview
  deriving DecidableEq

def disposition (loss rightsViolation unknown : Bool) (_profit _replicas : Nat) : Disposition :=
  if loss || rightsViolation then .blocked
  else if unknown then .defer
  else .eligibleForReview

theorem original_loss_noncompensatory (r u : Bool) (p n : Nat) :
    disposition true r u p n = .blocked := by rfl

theorem rights_noncompensatory (l u : Bool) (p n : Nat) :
    disposition l true u p n = .blocked := by cases l <;> rfl

theorem unknown_not_eligible (l r : Bool) (p n : Nat) :
    disposition l r true p n ≠ .eligibleForReview := by
  cases l <;> cases r <;> simp [disposition]

def recognizedByAny (a b : Bool) : Bool := a || b

theorem distinct_claim_preserved (b : Bool) : recognizedByAny true b = true := by rfl

def originalLost (previous current : Bool) : Bool := previous || current

theorem loss_persists (current : Bool) : originalLost true current = true := by rfl

def canUse (scopeMatches active granted reviewed unique : Bool) : Bool :=
  scopeMatches && active && granted && reviewed && unique

theorem scope_mismatch_no_use (a g r u : Bool) : canUse false a g r u = false := by rfl

theorem no_grant_no_use (s a r u : Bool) : canUse s a false r u = false := by
  cases s <;> cases a <;> rfl

theorem ambiguous_grant_no_use (s a g r : Bool) : canUse s a g r false = false := by
  cases s <;> cases a <;> cases g <;> cases r <;> rfl

def access (primary alt approved : Bool) : Bool := primary || (alt && approved)

theorem unapproved_alternative_no_access : access false true false = false := by rfl

end GaiaHeritage
