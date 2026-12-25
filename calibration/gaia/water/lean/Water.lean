import Std

/-! Finite arithmetic certificates; not a proof of Python or actual ecology. -/
namespace GaiaWater

def closing (s external transfer returned draw evap discharge : Int) : Int :=
  s + external + transfer + returned - draw - evap - discharge

theorem reach_balance (s i t r d e q : Int) :
    closing s i t r d e q + d + e + q = s + i + t + r := by
  unfold closing
  omega

theorem internal_transfer_cancels (su sd iu id ru rd du dd eu ed t q : Int) :
    closing su iu 0 ru du eu t + closing sd id t rd dd ed q =
      su + sd + iu + id + ru + rd - du - dd - eu - ed - q := by
  unfold closing
  omega

theorem consumption_nonnegative (draw returnWater : Int)
    (h : returnWater ≤ draw) : 0 ≤ draw - returnWater := by omega

theorem user_tracer_retention_nonnegative (draw added returned : Int)
    (h : returned ≤ draw + added) : 0 ≤ draw + added - returned := by omega

theorem diluted_mass_can_still_increase :
    ∃ q₁ q₂ m₁ m₂ : Nat,
      0 < q₁ ∧ 0 < q₂ ∧ m₁ ≤ 2*q₁ ∧ m₂ ≤ 2*q₂ ∧ m₁ < m₂ := by
  exact ⟨20, 21, 1, 2, by decide⟩

inductive Disposition where
  | blocked | defer | eligibleForReview
  deriving DecidableEq

def disposition (harm violated unknown : Bool) (_economicBenefit : Nat) :
    Disposition :=
  if harm || violated then .blocked
  else if unknown then .defer
  else .eligibleForReview

theorem no_economic_compensation (v u : Bool) (n : Nat) :
    disposition true v u n = .blocked := by
  cases v <;> cases u <;> rfl

theorem no_rights_compensation (h u : Bool) (n : Nat) :
    disposition h true u n = .blocked := by
  cases h <;> cases u <;> rfl

theorem unknown_not_eligible (h v : Bool) (n : Nat) :
    disposition h v true n ≠ .eligibleForReview := by
  cases h <;> cases v <;> simp [disposition]

end GaiaWater
