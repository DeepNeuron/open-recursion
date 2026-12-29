import Bridge

namespace Bridge

-- Post-registration stress tests. A promise to stay H periods can be
-- weaker than a funded path through every earlier withdrawal date.
def AnyDate (n H c p stock q : Nat) (fallback : Nat → Nat) : Prop :=
  ∃ x : Plan, Legal n H c x ∧ x H = q ∧ Funded n H p stock x ∧
    ∀ t ≤ H, n ≤ x t + fallback t

theorem any_date_iff (n H c p stock q : Nat) (fallback : Nat → Nat) :
    AnyDate n H c p stock q fallback ↔
    Handoff n H c p (fallback H) stock q ∧
    ∀ t ≤ H, n ≤ min q (c*t) + fallback t := by
  constructor
  · rintro ⟨x, ok, done, money, always⟩
    refine ⟨⟨x, ok, done, money, always H (Nat.le_refl _)⟩, ?_⟩
    intro t ht
    have cap := envelope ok t ht
    rw [done] at cap
    exact Nat.le_trans (always t ht) (Nat.add_le_add_right cap _)
  · rintro ⟨final, always⟩
    obtain ⟨pop, cap, _, cost⟩ := (feasible_iff ..).mp final
    have endEq : early q c H = q := Nat.min_eq_left cap
    have legal : Legal n H c (early q c) := early_legal pop
    refine ⟨early q c, legal, endEq, stock_test.mpr ?_, always⟩
    rw [accounting legal H (Nat.le_refl _), endEq]
    exact cost

theorem last_provider {n H c p stock q : Nat} {fallback : Nat → Nat}
    (short : fallback 0 < n) : ¬ AnyDate n H c p stock q fallback := by
  rintro ⟨x, ok, _, _, always⟩
  have h := always 0 (Nat.zero_le _)
  rw [ok.1] at h
  omega

-- Compare the SAME future hazard with and without an intervention.
-- The baseline is a declared counterfactual, not inferred from rescue history.
def CreatedVeto (n before after q : Nat) : Prop :=
  n ≤ before ∧ after + q < n

-- Destroying existing fallback capacity need not harm joint exit when
-- replaced by recipient-controlled capacity of adequate size.
theorem replacement (n before after q : Nat) (independent : n ≤ before) :
    ¬ CreatedVeto n before after q ↔ n - after ≤ q := by
  unfold CreatedVeto
  omega

-- Equal service and spending, identical endpoint dependency. An observed
-- shortage alone cannot tell whether a viable fallback was displaced.
theorem history_ambiguous :
    Handoff 3 3 1 1 3 9 0 ∧ ¬ Handoff 3 3 1 1 0 9 0 ∧
    CreatedVeto 3 3 0 0 ∧ ¬ CreatedVeto 3 0 0 0 ∧ ¬ CreatedVeto 3 3 0 3 := by
  simp only [feasible_iff, CreatedVeto]
  decide

#print axioms any_date_iff
#print axioms last_provider
#print axioms replacement
#print axioms history_ambiguous
end Bridge
