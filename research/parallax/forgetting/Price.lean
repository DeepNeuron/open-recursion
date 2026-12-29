import Std

namespace Price
/-- (hot?, cue?) is also the perfect plan (guard?, report?). -/
abbrev Pair := Bool × Bool

def bill (burn fee weight : Nat) (state plan : Pair) :=
  (if state.1 == plan.1 then 0 else if state.1 then burn else fee) +
  (if state.2 == plan.2 then 0 else weight)

def panel (f : Pair → Nat) :=
  f (false,false) + f (false,true) + f (true,false) + f (true,true)

def cost (burn fee weight : Nat) (a b : Pair) :=
  panel fun s => min (bill burn fee weight s a) (bill burn fee weight s b)

def misses (a b s : Pair) := if s == a || s == b then 0 else 1

private theorem two (a b : Pair) : 2 ≤ panel (misses a b) := by
  obtain ⟨x,y⟩ := a
  obtain ⟨u,v⟩ := b
  cases x <;> cases y <;> cases u <;> cases v <;> decide

variable (B F W : Nat)

private theorem perRow (s a b : Pair) (h : F ≤ B) :
    misses a b s * min F W ≤ min (bill B F W s a) (bill B F W s b) := by
  have single (p : Pair) (ne : s ≠ p) : min F W ≤ bill B F W s p := by
    unfold bill
    by_cases e : s.1 = p.1
    · have e' : s.2 ≠ p.2 := fun eq => ne (Prod.ext e eq)
      simp [e, e']
      omega
    · simp [e]
      split <;> omega
  by_cases ea : s = a
  · simp [misses, ea]
  by_cases eb : s = b
  · simp [misses, eb]
  have := single a ea
  have := single b eb
  simp [misses, ea, eb]
  omega

/-- Sharp price for a single retained bit, with a free query after encoding.
    There are at most two plans. At least two of the four states miss both. -/
theorem lower (h : F ≤ B) (a b : Pair) :
    2 * min F W ≤ cost B F W a b := by
  have enough := Nat.mul_le_mul_right (min F W) (two a b)
  unfold panel at enough
  simp only [Nat.add_mul] at enough
  have h0 := perRow B F W (false,false) a b h
  have h1 := perRow B F W (false,true) a b h
  have h2 := perRow B F W (true,false) a b h
  have h3 := perRow B F W (true,true) a b h
  unfold cost panel
  exact Nat.le_trans enough (Nat.add_le_add (Nat.add_le_add (Nat.add_le_add h0 h1) h2) h3)

theorem attained :
    ∃ a b, cost B F W a b = 2 * min F W := by
  by_cases e : F ≤ W
  · refine ⟨(true,false),(true,true), ?_⟩
    simp [cost, panel, bill]
    omega
  · refine ⟨(false,false),(true,false), ?_⟩
    simp [cost, panel, bill]
    omega

/-- An accuracy tie. Storing the cue and fixing guard to either value
    misses twice when judged by equal unit costs for individual mistakes. -/
theorem tie :
    cost 1 1 7 (true,false) (true,true) = 2 ∧
    cost 1 1 7 (false,false) (false,true) = 2 ∧
    cost 100 12 7 (true,false) (true,true) = 24 ∧
    cost 100 12 7 (false,false) (false,true) = 200 := by decide

#print axioms lower
#print axioms attained
#print axioms tie
end Price
