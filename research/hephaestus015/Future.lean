import Std

namespace Future

variable {W X Y : Type}

/-- One observation can simulate the other without knowing a future goal. -/
def Simulates (fine : W → X) (coarse : W → Y) : Prop :=
  ∃ translate : X → Y, ∀ w, translate (fine w) = coarse w

def AllDecisions (fine : W → X) (coarse : W → Y) : Prop :=
  ∀ (Action : Type) (policy : Y → Action),
    ∃ decoder : X → Action, ∀ w, decoder (fine w) = policy (coarse w)

theorem simulation_iff (fine : W → X) (coarse : W → Y) :
    Simulates fine coarse ↔ AllDecisions fine coarse := by
  constructor
  · rintro ⟨translate, h⟩ Action policy
    exact ⟨policy ∘ translate, fun w => congrArg policy (h w)⟩
  · intro h
    exact h Y id

/-- Separating all worlds is necessary and sufficient to match full information.
An arbitrary default action may be needed off the image. -/
theorem full_iff [Nonempty W] (obs : W → X) :
    AllDecisions obs id ↔ (∀ ⦃u v⦄, obs u = obs v → u = v) := by
  rw [← simulation_iff]
  constructor
  · rintro ⟨d, h⟩ u v eq
    exact (h u).symm.trans ((congrArg d eq).trans (h v))
  · intro inj
    classical
    let d : X → W := fun x =>
      if h : ∃ w, obs w = x then Classical.choose h else Classical.choice (inferInstance : Nonempty W)
    refine ⟨d, ?_⟩
    intro w
    have hw : ∃ v, obs v = obs w := ⟨w, rfl⟩
    simp only [d, dif_pos hw, id_eq]
    exact inj (Classical.choose_spec hw)

/-- Even one collision gives a binary goal that cannot be implemented. -/
theorem separating_goal (obs : W → X) {u v : W} (ne : u ≠ v) (eq : obs u = obs v) :
    ∃ goal : W → Bool, ∀ d : X → Bool, ¬ ∀ w, d (obs w) = goal w := by
  classical
  refine ⟨fun w => decide (w = v), ?_⟩
  intro d h
  have bad := (h u).symm.trans ((congrArg d eq).trans (h v))
  simp [ne] at bad

/-- Once task payoffs can depend directly on the record, the ordering can
reverse even for a finer record. Here the objective rewards indistinguishability. -/
theorem privacy [DecidableEq X] [DecidableEq Y] {fine : W → X} {coarse : W → Y} {u v : W}
    (dist : fine u ≠ fine v) (eq : coarse u = coarse v) :
    (if coarse u = coarse v then 1 else 0 : Nat) >
      (if fine u = fine v then 1 else 0 : Nat) := by
  simp [dist, eq]

#print axioms simulation_iff
#print axioms full_iff
#print axioms separating_goal
#print axioms privacy
end Future
