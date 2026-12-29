import Std

/- Provenance: ChatGPT GPT-6.2, 2026-12-28; limitation origin unknown.
   Finite identities and counterexamples, not a theorem of model efficacy. -/
namespace Scaffolding

def bit (b : Bool) : Int := if b then 1 else 0
def win (d b : Bool) : Int := if d && !b then 1 else 0
def loss (d b : Bool) : Int := if b && !d then 1 else 0

theorem paired_one (d b : Bool) :
    bit d - bit b = win d b - loss d b := by
  cases d <;> cases b <;> decide

def tally (f : Bool → Bool → Int) : List (Bool × Bool) → Int
  | [] => 0
  | (d,b) :: xs => f d b + tally f xs

theorem paired_total (xs : List (Bool × Bool)) :
    tally (fun d b => bit d - bit b) xs = tally win xs - tally loss xs := by
  induction xs with
  | nil => rfl
  | cons head tail ih =>
    obtain ⟨d,b⟩ := head
    simp only [tally]
    rw [paired_one, ih]
    omega

-- A tool can beat the unprompted baseline and still lose to a stronger prompt.
theorem weak_baseline_counterexample :
    ∃ a b d : Nat, a < d ∧ d < b := by
  exact ⟨4, 9, 7, by decide, by decide⟩

-- Returning runs suggests improvement while the fixed denominator reverses it.
theorem missingness_reversal : 7 * 10 > (8 * 8 : Nat) ∧ 7 < (8 : Nat) := by
  decide

-- Same total score, opposite case-level outcome.
theorem equal_score_opposite_cases :
    tally (fun d _ => bit d) [(true,false),(false,true)] =
      tally (fun _ b => bit b) [(true,false),(false,true)] ∧
    tally win [(true,false),(false,true)] = 1 ∧
    tally loss [(true,false),(false,true)] = 1 := by decide

-- A correct arithmetic flag does not logically entail supported reasoning.
theorem arithmetic_not_semantics :
    ∃ arithmeticCorrect causalClaimSupported : Bool,
      arithmeticCorrect = true ∧ causalClaimSupported = false := by
  exact ⟨true, false, rfl, rfl⟩

#print axioms paired_total
#print axioms weak_baseline_counterexample
#print axioms missingness_reversal
#print axioms equal_score_opposite_cases
#print axioms arithmetic_not_semantics
end Scaffolding

namespace Scaffolding

-- The Python boundary tests supply the discrete cutoffs. This arithmetic
-- argument is conditional on those cutoffs and does not prove Hoeffding.
theorem attainable_iff (n baseline gap : Nat) :
    (∃ candidate : Nat, candidate ≤ n ∧ baseline + gap ≤ candidate) ↔
    baseline + gap ≤ n := by
  constructor
  · rintro ⟨_, bounded, improves⟩
    exact Nat.le_trans improves bounded
  · intro h
    exact ⟨n, Nat.le_refl n, h⟩

theorem primary_ceiling (b : Nat) :
    (∃ d : Nat, d ≤ 1600 ∧ b + 199 ≤ d) ↔ b ≤ 1401 := by
  rw [attainable_iff]
  omega

theorem joint_ceiling (a b c : Nat) :
    (∃ d : Nat, d ≤ 1600 ∧ a + 199 ≤ d ∧ b + 199 ≤ d ∧ c + 119 ≤ d) ↔
    a ≤ 1401 ∧ b ≤ 1401 ∧ c ≤ 1481 := by
  constructor
  · rintro ⟨d, hd, ha, hb, hc⟩
    omega
  · intro h
    exact ⟨1600, by omega⟩

#print axioms attainable_iff
#print axioms primary_ceiling
#print axioms joint_ceiling
end Scaffolding
