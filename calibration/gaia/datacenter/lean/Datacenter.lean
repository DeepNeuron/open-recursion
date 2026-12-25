import Std

/-! Toy arithmetic and gate properties only; not Python or real-world safety. -/
namespace GaiaDatacenter

theorem shared_reserve_preserved (capacity community other reserve facility : Nat)
    (h : community + other + reserve + facility ≤ capacity) :
    facility + community + other ≤ capacity - reserve := by omega

theorem water_consumption_nonnegative (draw returned : Int)
    (h : returned ≤ draw) : 0 ≤ draw - returned := by omega

theorem energy_balance (it cooling overhead grid onsite : Nat)
    (h : it + cooling + overhead = grid + onsite) :
    it ≤ grid + onsite := by omega

theorem clean_claim_bounded (claim allocation facility : Nat)
    (h : claim ≤ min allocation facility) :
    claim ≤ allocation ∧ claim ≤ facility := by
  exact ⟨Nat.le_trans h (Nat.min_le_left _ _), Nat.le_trans h (Nat.min_le_right _ _)⟩

theorem material_partition (generated reused recycled disposed : Nat)
    (h : generated = reused + recycled + disposed) :
    reused + recycled ≤ generated := by omega

inductive Disposition where
  | blocked | defer | eligibleForReview
  deriving DecidableEq

def disposition (harm rightsViolation unknown matched : Bool) (_benefit : Nat) :
    Disposition :=
  if harm || rightsViolation then .blocked
  else if unknown || !matched then .defer
  else .eligibleForReview

theorem harm_noncompensatory (r u m : Bool) (benefit : Nat) :
    disposition true r u m benefit = .blocked := by rfl

theorem rights_noncompensatory (h u m : Bool) (benefit : Nat) :
    disposition h true u m benefit = .blocked := by cases h <;> rfl

theorem unknown_never_eligible (h r m : Bool) (benefit : Nat) :
    disposition h r true m benefit ≠ .eligibleForReview := by
  cases h <;> cases r <;> cases m <;> simp [disposition]

theorem unmatched_never_eligible (h r u : Bool) (benefit : Nat) :
    disposition h r u false benefit ≠ .eligibleForReview := by
  cases h <;> cases r <;> cases u <;> simp [disposition]

end GaiaDatacenter
