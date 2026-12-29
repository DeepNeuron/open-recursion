import Std

/-! Finite proposed certificates. Not a proof of the Python code or of
actual ecology, consent, non-domination, or operational permission. -/
namespace Gaia

inductive Gate where
  | supported | violated | unknown
  deriving DecidableEq

inductive Impact where
  | regenerative | neutral | degradative | indeterminate
  deriving DecidableEq

inductive Disposition where
  | blocked | defer | eligibleForReview
  deriving DecidableEq

def disposition (g : Gate) (i : Impact) : Disposition :=
  if g = .violated ∨ i = .degradative then .blocked
  else if g = .unknown ∨ i = .indeterminate then .defer
  else .eligibleForReview

theorem violation_blocks (i : Impact) :
    disposition .violated i = .blocked := by
  cases i <;> decide

theorem harm_blocks (g : Gate) :
    disposition g .degradative = .blocked := by
  cases g <;> decide

theorem unknown_gate_not_eligible (i : Impact) :
    disposition .unknown i ≠ .eligibleForReview := by
  cases i <;> decide

theorem unknown_impact_not_eligible (g : Gate) :
    disposition g .indeterminate ≠ .eligibleForReview := by
  cases g <;> decide

-- Cartesian interval subtraction encloses every admissible difference.
theorem delta_enclosure (bl bu al au b a : Int)
    (hb1 : bl ≤ b) (hb2 : b ≤ bu)
    (ha1 : al ≤ a) (ha2 : a ≤ au) :
    al - bu ≤ a - b ∧ a - b ≤ au - bl := by
  omega

end Gaia
