import Std

/-! A separate binary experiment at a fixed contrast and detection threshold.
No logarithm of zero. The AND law requires a transmitting medium. -/
namespace Grounding.Silence

def weight (xs : List Bool) := xs.countP id

/-- The true row is the peer activity vector or the all-false vector.
Each disagreeing report can alter the count by at most one. -/
def errors : List Bool → List Bool → Nat
  | x :: xs, y :: ys => (if x = y then 0 else 1) + errors xs ys
  | _, _ => 0

theorem change {xs ys : List Bool} (same : xs.length = ys.length) :
    weight xs ≤ weight ys + errors xs ys ∧ weight ys ≤ weight xs + errors xs ys := by
  induction xs generalizing ys with
  | nil => cases ys <;> simp_all [weight]
  | cons x xs ih =>
    cases ys with
    | nil => simp at same
    | cons y ys =>
      have h := ih (ys := ys) (by simpa using same)
      unfold weight at *
      cases x <;> cases y <;> simp [errors,List.countP_cons] <;> omega

def ideal (active : Bool) (peers : List Bool) :=
  peers.map fun p => active && p

theorem votes (active : Bool) (peers reports : List Bool) (f : Nat)
    (many : 2*f < weight peers)
    (same : peers.length = reports.length)
    (noise : errors (ideal active peers) reports ≤ f) :
    active = true ↔ f < weight reports := by
  have h := change (xs := ideal active peers) (ys := reports) (by simpa [ideal] using same)
  have zero : weight (ideal false peers) = 0 := by
    clear h noise same many
    induction peers <;> simp_all [weight,ideal,List.countP_cons]
  cases active
  · simp only [zero] at h
    simp only [Bool.false_eq_true,false_iff]
    omega
  · have eq : ideal true peers = peers := by simp [ideal]
    rw [eq] at h noise
    simp only [true_iff]
    omega

/-- Exactly 2f responsive peers permit the same report with the
focal device either silent or responsive. -/
theorem tie (f : Nat) :
    ∃ peers reports : List Bool, weight peers = 2*f ∧ peers.length = reports.length ∧
      errors (ideal true peers) reports = f ∧ errors (ideal false peers) reports = f := by
  induction f with
  | zero => exact ⟨[],[],rfl,rfl,rfl,rfl⟩
  | succ f ih =>
    obtain ⟨p,r,w,l,t,n⟩ := ih
    refine ⟨true :: true :: p,true :: false :: r,?_⟩
    simp only [weight,List.countP_cons,ideal,List.map_cons,errors,List.length_cons] at *
    simp_all <;> omega

end Grounding.Silence
#print axioms Grounding.Silence.votes
#print axioms Grounding.Silence.tie
