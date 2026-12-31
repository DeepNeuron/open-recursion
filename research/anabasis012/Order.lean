import Std
namespace Provisional

variable {V : Type} {E : V → V → Prop} {D : V → Prop} {x y z : V}

-- V contains only pre-present vertices. D describes the incoming edges
-- to a separate present sink. Paths have positive length.
inductive Path (E : V → V → Prop) : V → V → Prop
  | one {x y} : E x y → Path E x y
  | step {x y z} : Path E x y → E y z → Path E x z

theorem chain (h : Path E x y) (g : Path E y z) : Path E x z := by
  induction g with
  | one e => exact .step h e
  | step _ e ih => exact .step ih e

-- One unit pulse with all other inputs initially low. The two
-- constructors are the injection and the OR propagation rule.
inductive Active (E : V → V → Prop) (x : V) : V → Prop
  | inject : Active E x x
  | relay {y z} : Active E x y → E y z → Active E x z

theorem signal : Active E x y ↔ x = y ∨ Path E x y := by
  constructor
  · intro h
    induction h with
    | inject => exact .inl rfl
    | relay _ e ih =>
      right
      rcases ih with rfl | p
      · exact .one e
      · exact .step p e
  · rintro (rfl | p)
    · exact .inject
    induction p with
    | one e => exact .relay .inject e
    | step _ e ih => exact .relay ih e

def earlier (E : V → V → Prop) (x y : V) := x ≠ y ∧ Active E x y

theorem pulseOrder (dag : ∀ i, ¬ Path E i i) : earlier E x y ↔ Path E x y := by
  rw [earlier, signal]
  exact ⟨fun h => h.2.resolve_left h.1, fun p =>
    ⟨fun eq => dag x (eq ▸ p : Path E x x), .inr p⟩⟩

def hits (E : V → V → Prop) (D : V → Prop) (x : V) :=
  ∃ y, Active E x y ∧ D y

def maximal (E : V → V → Prop) (A : V → Prop) (x : V) :=
  A x ∧ ∀ y, Path E x y → ¬ A y

theorem localHit (h : D x) : hits E D x := ⟨x, .inject, h⟩

theorem propagate (p : Path E x y) (h : hits E D y) : hits E D x := by
  obtain ⟨z, a, d⟩ := h
  refine ⟨z, signal.mpr (.inr ?_), d⟩
  rcases signal.mp a with rfl | q
  · exact p
  · exact chain p q

theorem mandatory (h : maximal E (hits E D) x) : D x := by
  obtain ⟨y, a, d⟩ := h.1
  rcases signal.mp a with rfl | p
  · exact d
  · exact False.elim (h.2 y p (localHit d))

-- Well-founded descent here goes FORWARD in causal order. It is
-- guaranteed by finiteness and acyclicity in the experiment.
theorem interval (wf : WellFounded (fun y x => Path E x y)) (B : V → Prop) :
    hits E B = hits E D ↔
      (∀ i, maximal E (hits E D) i → B i) ∧ (∀ i, B i → hits E D i) := by
  constructor
  · intro eq
    rw [← eq]
    exact ⟨fun _ => mandatory, fun _ => localHit⟩
  · rintro ⟨lo,hi⟩
    funext i
    apply propext
    constructor
    · rintro ⟨j, a, b⟩
      rcases signal.mp a with rfl | p
      · exact hi _ b
      · exact propagate p (hi _ b)
    · induction i using wf.induction with
      | h i ih =>
        intro a
        by_cases m : ∀ j, Path E i j → ¬ hits E D j
        · exact localHit (lo i ⟨a,m⟩)
        · apply Classical.byContradiction
          intro nope
          exact m (fun j p hj => nope (propagate p (ih j p hj)))

-- Every simultaneous assignment of the optional inputs works.
def choose (E : V → V → Prop) (A bits : V → Prop) (i : V) :=
  maximal E A i ∨ (A i ∧ bits i)

theorem freeChoice (wf : WellFounded (fun y x => Path E x y)) (bits : V → Prop) :
    hits E (choose E (hits E D) bits) = hits E D := by
  apply (interval wf _).mpr
  exact ⟨fun _ m => .inl m, fun _ h => h.elim And.left And.left⟩

theorem optionalBit {A bits : V → Prop} (a : A x) (m : ¬ maximal E A x) :
    choose E A bits x ↔ bits x :=
  ⟨fun h => (h.resolve_left m).2, fun b => .inr ⟨a,b⟩⟩

-- All other pre-present vertices are clamped to zero.
theorem isolate : (∃ j, j = x ∧ D j) ↔ D x := by simp

end Provisional
