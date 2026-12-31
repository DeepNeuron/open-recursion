import Grid

namespace Standing

variable {X : Type}

/-- Removing one decline requires at least one disagreement. -/
theorem count_bound {r : X → X → Bool} (grid : List X) {f g : Rule X}
    {ys : List X} (hf : Mono r f) (data : acceptsAll ys f) :
    grid.countP (close r ys) ≤ grid.countP g + distance grid f g := by
  unfold distance
  induction grid with
  | nil => simp
  | cons x xs ih =>
    simp only [List.countP_cons]
    cases hc : close r ys x with
    | false => simp only [Bool.false_eq_true, if_false]; omega
    | true =>
      have fx := least hf data hc
      cases hg : g x <;> simp [fx, hg] <;> omega

namespace Grid

def admissible (f g : Rule Point) : Prop :=
  Mono rel f ∧ Mono rel g ∧ mistakes yes no f ≤ 1 ∧ distance grid f g ≤ 7

private theorem capacity : ∀ ys ∈ retained yes 1, 20 ≤ grid.countP (close rel ys) := by
  decide

theorem at_least_thirteen {f g : Rule Point} (h : admissible f g) :
    13 ≤ grid.countP g := by
  obtain ⟨mono, _, errs, dist⟩ := h
  have missesOne : misses yes f ≤ 1 := Nat.le_trans (Nat.le_add_right _ _) errs
  obtain ⟨ys, hy, data⟩ := retain_fit yes f 1 missesOne
  have h1 := capacity ys hy
  have h2 := count_bound (g := g) grid mono data
  omega

def exampleRule : List Point := [(1,5), (2,6), (4,7), (6,8)]

theorem thirteen_attained : ∃ f g, admissible f g ∧ grid.countP g = 13 := by
  exact ⟨close rel dropMiddle, close rel exampleRule,
    ⟨closure_mono law _, closure_mono law _, by decide, by decide⟩, by decide⟩

def shared : List Point := [(1,6),(1,7),(1,8),(2,7),(2,8),(3,8)]

set_option maxHeartbeats 4000000 in
private theorem cover : ∀ p ∈ grid,
    (p ∈ shared → ∀ ys ∈ retained yes 1, 8 ≤ bound rel grid ys p) ∧
    (p ∉ shared → ∃ ys ∈ retained yes 1,
      mistakes yes no (close rel ys) ≤ 1 ∧ bound rel grid ys p ≤ 7) := by
  decide

theorem six_shared : shared.Nodup ∧ shared.length = 6 ∧ shared ⊆ grid ∧
    ∀ p ∈ grid, (∀ f g, admissible f g → g p = true) ↔ p ∈ shared := by
  refine ⟨by decide, by decide, ?_, ?_⟩
  · exact fun p h => (by decide : ∀ q ∈ shared, q ∈ grid) p h
  · intro p hp
    constructor
    · intro all
      apply Classical.byContradiction
      intro h
      obtain ⟨ys, _, ok, cost⟩ := (cover p hp).2 h
      obtain ⟨f, g, hf, hg, fit, dist, take⟩ := witness law ys ok cost
      have bad := all f g ⟨hf, hg, fit, dist⟩
      simp [take] at bad
    · intro h f g a
      cases eq : g p with
      | true => rfl
      | false =>
        obtain ⟨hf, hg, ok, dist⟩ := a
        have z : Possible rel grid yes no p 1 7 false := ⟨f, g, hf, hg, ok, dist, eq⟩
        have bad := obstruction ((cover p hp).1 h) z
        omega

#print axioms count_bound
#print axioms at_least_thirteen
#print axioms thirteen_attained
#print axioms six_shared
end Grid
end Standing
