import Pair

namespace MoralAttention.Weighted

/- An edge is witnessed by some admissible plan leaving two identities
in the same terminal information cell. Feed in only optimal plans to ask
what they must all determine. -/
variable {Plan Subject Answer Value : Type}
def Edge (readout : Plan → Subject → Answer) (i j : Subject) :=
  ∃ p, readout p i = readout p j

def Required (readout : Plan → Subject → Answer) (f : Subject → Value) :=
  ∀ p i j, readout p i = readout p j → f i = f j

theorem common_iff (readout : Plan → Subject → Answer) (f : Subject → Value) :
    Required readout f ↔ ∀ i j, Edge readout i j → f i = f j := by
  constructor
  · rintro h i j ⟨p,e⟩
    exact h p i j e
  · exact fun h p i j e => h i j ⟨p,e⟩

inductive Path (r : Subject → Subject → Prop) (i : Subject) : Subject → Prop
  | here : Path r i i
  | step {j k} (p : Path r i j) (e : r j k) : Path r i k

theorem components (readout : Plan → Subject → Answer) (f : Subject → Value) :
    Required readout f ↔ ∀ i j, Path (Edge readout) i j → f i = f j := by
  rw [common_iff]
  constructor
  · intro h i j p
    induction p with
    | here => rfl
    | step _ e ih => exact ih.trans (h _ _ e)
  · exact fun h i j e => h i j (.step .here e)

/-- Three distinct identities costing (2,2,1). Four credits cover them,
but three cannot. The first two can never receive the same transcript.
Either one can share a transcript with the third. -/
theorem bridge :
    Cover 4 [1,1,0] ∧ ¬ Cover 3 [1,1,0] ∧
    ¬ Together 1 1 4 [0] ∧ Together 1 0 4 [1] ∧
    price [1,0] ≤ 3 ∧ price [1] ≤ 3 := by
  simp only [capacity, pair_test]
  decide

inductive Id | a | b | c
  deriving DecidableEq
open Id

/-- The one-question policies isolate A and B respectively. -/
def which (isolateA : Bool) (i : Id) :=
  if isolateA then decide (i = a) else decide (i = b)

theorem separate_without_common_fact (f : Id → Value) (h : Required which f) :
    (∀ p, which p a ≠ which p b) ∧ ∀ i j, f i = f j := by
  have ac := h false a c rfl
  have bc := h true b c rfl
  have eq (i : Id) : f i = f c := by cases i <;> first | assumption | rfl
  exact ⟨by intro p; cases p <;> decide, fun i j => (eq i).trans (eq j).symm⟩

#print axioms common_iff
#print axioms components
#print axioms bridge
#print axioms separate_without_common_fact
end MoralAttention.Weighted
