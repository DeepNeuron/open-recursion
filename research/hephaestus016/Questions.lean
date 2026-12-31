import Grid

namespace Standing.Grid

def eligible (p : Point) : Bool :=
  decide (p ≠ target ∧ p ∉ yes ∧ p ∉ no)

def plusYes (p : Point) := if p.1 < p.2 then p :: yes else yes
def plusNo (p : Point) := if p.1 < p.2 then no else p :: no

/-- The candidate past rules below suffice to exhibit a cheap reversal
after every possible single additional comparison on this respondent. -/
def casesFor (p : Point) : List (List Point) :=
  [p :: dropMiddle, p :: [(2,3),(4,5)], dropMiddle]

set_option maxHeartbeats 2000000 in
private theorem witnesses :
    ∀ p ∈ grid, eligible p = true → ∃ ys ∈ casesFor p,
      mistakes (plusYes p) (plusNo p) (close rel ys) ≤ 1 ∧ bound rel grid ys target ≤ 7 := by
  decide

theorem one_insufficient {p : Point} (hp : p ∈ grid) (ok : eligible p = true) :
    Possible rel grid (plusYes p) (plusNo p) target 1 7 false := by
  obtain ⟨ys, _, fit, cost⟩ := witnesses p hp ok
  exact witness law ys fit cost

def strong : List Point := (3,4) :: (5,6) :: yes
def alternate : List Point := (3,5) :: (5,6) :: yes

theorem eligible_pairs :
    [((3,4) : Point), (3,5), (5,6)].Nodup ∧
    ∀ p ∈ [((3,4) : Point), (3,5), (5,6)], p ∈ grid ∧ eligible p = true ∧ p.1 < p.2 := by
  decide

theorem strong_price (k : Nat) :
    Possible rel grid strong no target 1 k false ↔ 9 ≤ k := by
  constructor
  · exact obstruction (by decide)
  · intro h
    exact witness law ((5,6) :: yes) (by decide)
      (Nat.le_trans (by decide : bound rel grid ((5,6) :: yes) target ≤ 9) h)

theorem alternate_price (k : Nat) :
    Possible rel grid alternate no target 1 k false ↔ 8 ≤ k := by
  constructor
  · exact obstruction (by decide)
  · intro h
    exact witness law [(3,5),(5,6),(2,3),(4,5)] (by decide)
      (Nat.le_trans (by decide : bound rel grid [(3,5),(5,6),(2,3),(4,5)] target ≤ 8) h)

/-- Check feasibility separately so exclusion is never inferred from empty data. -/
theorem still_possible (ys : List Point) (h : ys = strong ∨ ys = alternate) :
    Possible rel grid ys no target 1 7 true := by
  have m := closure_mono law ys
  refine ⟨_, _, m, m, ?_, ?_, ?_⟩ <;> rcases h with rfl | rfl <;> decide

#print axioms one_insufficient
#print axioms eligible_pairs
#print axioms strong_price
#print axioms alternate_price
#print axioms still_possible
end Standing.Grid
