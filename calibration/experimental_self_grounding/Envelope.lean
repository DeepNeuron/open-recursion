import Std

/-! A direct two-sided check on an instrument contract. Work in units
where gain bounds are integer. The list can contain all ordered time pairs.
Their squared differences sum to 2 n² times finite population variance. -/
namespace Grounding.Envelope

def power (pairs : List (T × T)) (x : T → Int) :=
  (pairs.map fun p => (x p.1 - x p.2) * (x p.1 - x p.2)).sum

def respects (pairs : List (T × T)) (x y : T → Int) (lo hi : Int) :=
  ∀ p ∈ pairs,
    let dx := x p.1 - x p.2
    let dy := y p.1 - y p.2
    lo*lo*(dx*dx) ≤ dy*dy ∧ dy*dy ≤ hi*hi*(dx*dx)

theorem sum_bounds (pairs : List (T × T)) (x y : T → Int) (lo hi : Int)
    (ok : respects pairs x y lo hi) :
    lo*lo*power pairs x ≤ power pairs y ∧ power pairs y ≤ hi*hi*power pairs x := by
  induction pairs with
  | nil => simp [power]
  | cons p ps ih =>
    have head := ok p (by simp)
    have rest := ih (fun q h => ok q (by simp [h]))
    simp only [power,List.map_cons,List.sum_cons,Int.mul_add] at head rest ⊢
    omega

/-- Reject every admissible input if observed scatter is above the
largest or below the smallest allowed output. No converse is assumed. -/
theorem reject (pairs : List (T × T)) (y : T → Int) (lo hi low high : Int) (hl : 0 ≤ lo) (hh : 0 ≤ hi)
    (outside : power pairs y < lo*lo*low ∨ hi*hi*high < power pairs y) :
    ¬ ∃ x, low ≤ power pairs x ∧ power pairs x ≤ high ∧ respects pairs x y lo hi := by
  rintro ⟨x,l,h,ok⟩
  have := sum_bounds pairs x y lo hi ok
  have := Int.mul_le_mul_of_nonneg_left l (Int.mul_nonneg hl hl)
  have := Int.mul_le_mul_of_nonneg_left h (Int.mul_nonneg hh hh)
  omega

end Grounding.Envelope
#print axioms Grounding.Envelope.reject
