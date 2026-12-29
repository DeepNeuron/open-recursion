import Atomic

/- Exploratory control. Two two-output regions with both internal and
   crossing edges. All sources precede both sinks. -/
namespace BatchCut
open MultiCut

def edge (u v : Fin 4) := u.val < 2 ∧ 2 ≤ v.val
def left (u : Fin 4) := u = 0 ∨ u = 2
def right (u : Fin 4) := u = 1 ∨ u = 3

theorem originalDAG : ∀ u v, edge u v → u.val < v.val := by
  unfold edge
  decide

theorem leftAlone : Atomic edge left := by
  refine ⟨fun v => if v = 1 then 0 else if v = 3 then 2 else 1, 1, ?_, ?_⟩ <;>
    unfold left
  · decide
  · unfold edge
    decide

theorem rightAlone : Atomic edge right := by
  refine ⟨fun v => if v = 0 then 0 else if v = 2 then 2 else 1, 1, ?_, ?_⟩ <;>
    unfold right
  · decide
  · unfold edge
    decide

theorem incompatible :
    ¬ ∃ t : Fin 4 → Nat, t 0 = t 2 ∧ t 1 = t 3 ∧
      ∀ u v, edge u v → ¬ (left u ∧ left v) → ¬ (right u ∧ right v) → t u < t v := by
  rintro ⟨t, hL, hR, step⟩
  have lr := step 0 3 (by unfold edge; decide) (by unfold left; decide) (by unfold right; decide)
  have rl := step 1 2 (by unfold edge; decide) (by unfold left; decide) (by unfold right; decide)
  omega

end BatchCut
