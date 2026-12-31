import Recovery

namespace Lab

/-- Rejection of AB and CD bounds permission from above. -/
theorem envelope (f : Rule) (hd : Down f) (ab : f 3 = false) (cd : f 12 = false) :
    ∀ s, f s = true → allowed s = true := by
  have cover : ∀ s : State, allowed s = true ∨ subset 3 s = true ∨ subset 12 s = true :=
    by decide
  intro s hs
  rcases cover s with h | h | h
  · exact h
  · have := hd.2 3 s h hs; simp [ab] at this
  · have := hd.2 12 s h hs; simp [cd] at this

theorem weaken {f g : Rule} (inc : ∀ s, f s = true → g s = true)
    {s : State} {k : Nat} (v : Viable f k s) : Viable g k s := by
  obtain ⟨r, a, h⟩ := v
  exact ⟨r, a, fun t ht => ⟨inc t (h t ht).1, (h t ht).2⟩⟩

theorem two_answers (f : Rule) (hd : Down f) (ab : f 3 = false) (cd : f 12 = false) :
    ¬ tradeB f 1 4 := by
  intro h
  have bad := (one _).mp (weaken (envelope f hd ab cd) h.2)
  exact (by decide : ¬ size (addLoss 4 2) ≤ 1) bad

/-- Accepting BC and AD gives permission for all their subsets. -/
def floorRule (s : State) := subset s 6 || subset s 9

theorem four_answers (f : Rule) (hd : Down f)
    (ab : f 3 = false) (cd : f 12 = false) (bc : f 6 = true) (ad : f 9 = true) :
    tradeB f 1 0 ∧ Viable f 1 4 ∧ f (addLoss 4 2) = true ∧
    ¬ tradeB f 1 4 ∧ tradeB f 2 4 ∧ ¬ tradeB f 2 1 := by
  have lo : ∀ s, floorRule s = true → f s = true := by
    intro s h
    rcases Bool.or_eq_true_iff.mp h with h | h
    · exact hd.2 s 6 h bc
    · exact hd.2 s 9 h ad
  have singles : ∀ s, small s = true → floorRule s = true ∧ can 1 small s = true :=
    by decide
  have repair : ∀ s, floorRule s = true → can 2 floorRule s = true := by decide
  refine ⟨⟨by decide, weaken lo ⟨small, by decide, singles⟩⟩,
    weaken lo ⟨small, by decide, singles⟩, bc, two_answers f hd ab cd,
    ⟨by decide, weaken lo ⟨floorRule, by decide, fun t ht => ⟨ht, repair t ht⟩⟩⟩, ?_⟩
  intro h
  have bad := (two _).mp (weaken (envelope f hd ab cd) h.2)
  exact (by decide : allowed (addLoss 1 2) ≠ true) bad

#print axioms two_answers
#print axioms four_answers
end Lab
