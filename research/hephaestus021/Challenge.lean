import Detector

/- Exploratory stress test. Hold a seven-channel observation fixed and
   loosen the outer assumption from one wrong reading to two. -/
namespace Closure.Detector

def spike (t : Nat) : Panel := ⟨(0,t),(0,0),(0,0),0⟩
def empty : World := ⟨0,0,0,0⟩
def atFive (t : Nat) : World := ⟨0,0,t,0⟩

theorem narrow (t : Nat) : seven (signal empty) (spike t) ≤ 1 := by
  simp [seven, six, pairCost, diff, signal, empty, spike]
  split <;> omega

/-- Two errors leave at least one intact complementary pair.
    Its sum is the hidden total. -/
theorem two_options (x : World) (t : Nat)
    (h : seven (signal x) (spike t) ≤ 2) : total x = 0 ∨ total x = t := by
  unfold seven six at h
  have cases3 : pairCost (signal x).u (spike t).u = 0 ∨
      pairCost (signal x).v (spike t).v = 0 ∨
      pairCost (signal x).w (spike t).w = 0 := by omega
  unfold total
  rcases cases3 with hu | hv | hw
  · have eq := pair_zero _ _ hu
    simp only [signal, spike] at eq
    omega
  · have eq := pair_zero _ _ hv
    simp only [signal, spike] at eq
    omega
  · have eq := pair_zero _ _ hw
    simp only [signal, spike] at eq
    omega

/-- A passes even though one-error reliability cannot be established. -/
theorem one :
    (∀ x, seven (signal x) (spike 1) ≤ 2 → A x) ∧
    seven (signal (atFive 1)) (spike 1) = 2 ∧
    seven (signal empty) (spike 1) = 1 := by
  refine ⟨?_, by decide, by decide⟩
  intro x h
  have ht := two_options x 1 h
  unfold total at ht
  unfold A moment
  omega

/-- At two the decision survives, but neither A nor its negation is forced. -/
theorem two :
    (∀ x, seven (signal x) (spike 2) ≤ 2 → Q x) ∧
    (seven (signal empty) (spike 2) ≤ 1 ∧ A empty) ∧
    (seven (signal ⟨0,0,2,0⟩) (spike 2) ≤ 2 ∧ ¬ A ⟨0,0,2,0⟩) := by
  refine ⟨?_, ⟨narrow 2, ?_⟩, ?_⟩
  · intro x h
    have := two_options x 2 h
    unfold Q
    omega
  · unfold A
    decide
  · unfold A
    decide

/-- At three even the decision can reverse. -/
theorem three :
    (seven (signal empty) (spike 3) ≤ 1 ∧ Q empty) ∧
    (seven (signal (atFive 3)) (spike 3) ≤ 2 ∧ ¬ Q (atFive 3)) := by
  unfold Q
  decide

#print axioms narrow
#print axioms two_options
#print axioms one
#print axioms two
#print axioms three

end Closure.Detector
