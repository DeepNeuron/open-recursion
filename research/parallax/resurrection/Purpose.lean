import Moments

namespace Resurrection
variable {W E O A : Type}

/-- Exact recovery is possible just when the target is constant over
    physically indistinguishable worlds. -/
theorem identifiable (observe : W → O) (goal : W → Bool) :
    (∃ read : O → Bool, ∀ w, read (observe w) = goal w) ↔
    (∀ x y, observe x = observe y → goal x = goal y) := by
  classical
  constructor
  · rintro ⟨read,h⟩ x y e
    rw [← h x,← h y,e]
  · intro h
    refine ⟨fun o => if t : ∃ w, observe w = o then goal t.choose else false, ?_⟩
    intro w
    have t : ∃ u, observe u = observe w := ⟨w,rfl⟩
    simp only [dif_pos t]
    exact h _ _ t.choose_spec

/-- Finite decision trees can choose a different next probe after every answer. -/
inductive Plan (E O A : Type) where
  | stop (answer : A)
  | ask (probe : E) (follow : O → Plan E O A)

def run (oracle : E → O) : Plan E O A → A
  | .stop a => a
  | .ask e k => run oracle (k (oracle e))

theorem same_run (left right : E → O) (h : ∀ e, left e = right e)
    (p : Plan E O A) : run left p = run right p := by
  rw [funext h]

/-- Opposite purposes can leave the entire physical response unchanged.
    Any fixed strategy guesses right on exactly one of the paired worlds. -/
theorem twin (physical : Bool → E → O) (h : ∀ e, physical true e = physical false e)
    (p : Plan E O Bool) :
    (run (physical true) p == true).toNat +
    (run (physical false) p == false).toNat = 1 := by
  rw [same_run _ _ h p]
  cases run (physical false) p <;> decide

/-- True means the maker preferred suppression. The record is the
    assembly selected with both options available and no other constraint. -/
def selected (quietStraight goal : Bool) := quietStraight == goal

theorem witness (quietStraight goal : Bool) :
    ((selected quietStraight goal == quietStraight) = goal) ∧
    ((!selected quietStraight goal == quietStraight) = !goal) := by
  cases quietStraight <;> cases goal <;> decide

theorem unknown_polarity (quietStraight : Bool) :
    ¬ ∃ decode : Bool → Bool, ∀ goal flipped : Bool,
      decode (if flipped then !selected quietStraight goal else selected quietStraight goal) = goal := by
  rintro ⟨decode,h⟩
  have a := h true false
  have b := h false true
  cases quietStraight <;> simp [selected] at a b <;> simp [a] at b

end Resurrection
