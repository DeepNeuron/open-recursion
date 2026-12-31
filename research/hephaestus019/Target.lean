import Capacity

namespace MoralAttention

private theorem one {n k s : Nat} (p : Reach 1 n k s) : k ≤ s := by
  have h := limits p
  simp [cap] at h
  omega

private theorem two {n k s : Nat} (p : Reach 2 n k s) : 2*k ≤ 2+s := by
  have h := limits p
  simp [cap] at h
  cases p with
  | keep => omega
  | skipD => omega
  | ask l r => have := one l; have := one r; omega

/-- Sacrificing protection for the dependent in s worlds can buy
at most s/2 urgent successes beyond two in the four-world case. -/
theorem exchange {k s : Nat} (p : Reach 3 4 k s) : 2*k ≤ 4+s := by
  generalize hn : 4 = n at p
  cases p with
  | keep => omega
  | skipD => omega
  | ask l r => have := two l; have := two r; omega

/-- At H > D, attaining the optimum D forces every urgent success
and the loss of the dependent's protection in every world. -/
theorem sacrifice {H D k s : Nat} (h : D < H) (p : Reach 3 4 k s)
    (urgent : k < 4 → H ≤ D) : k = 4 ∧ s = 4 := by
  have := limits p
  have := exchange p
  omega

theorem target (H D t : Nat) : Joint 3 4 H D t ↔ min H D ≤ t := by
  rw [frontier 2]
  simp [cap]
  omega

/-- Direct leaves can cover at most three identities. -/
theorem direct {k : Nat} (p : k ≤ 3) : k < 4 := by omega

theorem balanced {l r i j u v : Nat}
    (left : Reach 2 l i u) (right : Reach 2 r j v)
    (size : l+r = 4) (all : i+j = 4) : l = 2 ∧ r = 2 := by
  have a := limits left
  have b := limits right
  simp [cap] at a b
  omega

theorem witness : Reach 3 4 4 4 :=
  .ask (.skipD (Nat.le_refl 2) (Nat.le_refl 2))
       (.skipD (Nat.le_refl 2) (Nat.le_refl 2))

theorem floor_for_dependent {k : Nat} (p : Reach 3 4 k 0) : k ≤ 2 := by
  have := exchange p
  omega

/-- The same four urgent possibilities at one extra credit. -/
theorem fourth_credit : Reach 4 4 4 0 ∧ ¬ Joint 3 4 9 4 0 := by
  exact ⟨reserve witness, by rw [target]; decide⟩

#print axioms exchange
#print axioms sacrifice
#print axioms target
#print axioms direct
#print axioms balanced
#print axioms witness
#print axioms floor_for_dependent
#print axioms fourth_credit
end MoralAttention
