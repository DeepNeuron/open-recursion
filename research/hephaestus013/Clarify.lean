import Threshold

/-!
Exploratory extension. A new comparison, if needed, is answered
strictly and truthfully under the same valuation. It is not charged
as a physical sensor. No claim about the cost of elicitation.
-/
namespace Clarify
open Threshold

inductive Choice where
  | keep | ask | leave

-- Values per two-state cell. The parity program retains on high.
def amount (v d : Int) : Choice → Int
  | .keep => low v d + high v d
  | .ask => high v d - 4
  | .leave => 0

def optimal (v d : Int) (a : Choice) :=
  base (low v d) (high v d) ≤ amount v d a ∧
  best (low v d) (high v d) 1 ≤ amount v d a

theorem intervals (v d : Int) :
    (optimal v d .keep ↔ d ≤ 8*v-12) ∧
    (optimal v d .ask ↔ 8*v-12 ≤ d ∧ d ≤ 8*v+12) ∧
    (optimal v d .leave ↔ 8*v+12 ≤ d) := by
  simp only [optimal, amount, best, base, oracle, low, high]
  omega

-- All priced experiments are included in best. In the two gaps
-- one endpoint valuation rejects every paid observation and the
-- other strictly prefers one to either immediate action.
def gap (d : Int) := (12 < d ∧ d < 28) ∨ (36 < d ∧ d < 52)
def askMargin (v d : Int) := best (low v d) (high v d) 1 - base (low v d) (high v d)

theorem disagree (d : Int) (h : gap d) :
    (0 < askMargin 3 d ∧ askMargin 5 d < 0) ∨
    (askMargin 3 d < 0 ∧ 0 < askMargin 5 d) := by
  unfold gap at h
  unfold askMargin best base oracle low high
  omega

theorem no_comparison (d : Int) (h : ¬ gap d) :
    ∃ a, ∀ v, fits v → optimal v d a := by
  unfold gap at h
  by_cases small : d ≤ 12
  · refine ⟨.keep, fun v hv => (intervals v d).1.mpr ?_⟩
    unfold fits at hv
    omega
  by_cases large : 52 ≤ d
  · refine ⟨.leave, fun v hv => (intervals v d).2.2.mpr ?_⟩
    unfold fits at hv
    omega
  refine ⟨.ask, fun v hv => (intervals v d).2.1.mpr ?_⟩
  unfold fits at hv
  omega

-- t is twice the comparison price (7/2 or 9/2). The higher
-- valuation chooses keep in the comparison but can still ask in the task.
theorem one_comparison (d : Int) (h : gap d) :
    ∃ t : Int, (t = 7 ∨ t = 9) ∧ ∃ lo hi : Choice,
      ∀ v, fits v → optimal v d (if 2*v < t then lo else hi) := by
  unfold gap at h
  rcases h with h | h
  · refine ⟨if d ≤ 20 then 7 else 9, by split <;> simp, .ask, .keep, ?_⟩
    intro v hv
    unfold fits at hv
    split <;> split <;> simp only [(intervals v d).2.1, (intervals v d).1] <;> omega
  · refine ⟨if d ≤ 44 then 7 else 9, by split <;> simp, .leave, .ask, ?_⟩
    intro v hv
    unfold fits at hv
    split <;> split <;> simp only [(intervals v d).2.2, (intervals v d).2.1] <;> omega

end Clarify

#print axioms Clarify.intervals
#print axioms Clarify.disagree
#print axioms Clarify.no_comparison
#print axioms Clarify.one_comparison
