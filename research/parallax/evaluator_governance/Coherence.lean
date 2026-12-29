import Std

/- Supplementary theorem. Nodes are the finite set of realized outcomes.
   A weak edge x → y requires rank x ≤ rank y. Strict edges additionally
   require <. Include every strict edge in the weak relation. -/
namespace Coherence

variable {X : Type}
inductive Path (edge : X → X → Prop) : X → X → Prop
  | refl (x) : Path edge x x
  | step {x y z} : Path edge x y → edge y z → Path edge x z

def Fits (edge strict : X → X → Prop) (r : X → Nat) : Prop :=
  (∀ x y, edge x y → r x ≤ r y) ∧ (∀ x y, strict x y → r x < r y)

theorem path_le {edge strict : X → X → Prop} {r : X → Nat}
    (fits : Fits edge strict r) {x y : X} (p : Path edge x y) : r x ≤ r y := by
  induction p with
  | refl => exact Nat.le_refl _
  | step _ last ih => exact Nat.le_trans ih (fits.1 _ _ last)

private theorem counts (xs : List X) (p q : X → Bool)
    (sub : ∀ z, p z → q z) :
    xs.countP p ≤ xs.countP q ∧
    ∀ z ∈ xs, ¬ p z → q z → xs.countP p < xs.countP q := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have weak := ih.1
    have inc := sub x
    constructor
    · cases px : p x <;> cases qx : q x <;>
        simp [List.countP_cons, px, qx] at inc ⊢ <;> omega
    · intro z mem hp hq
      rcases List.mem_cons.mp mem with rfl | hz
      · simp [List.countP_cons, hp, hq] <;> omega
      · have lt := ih.2 z hz hp hq
        cases px : p x <;> cases qx : q x <;>
          simp [List.countP_cons, px, qx] at inc ⊢ <;> omega

/-- There is one ranking exactly when no required strict comparison
    has a return path. Equalities around all-weak cycles are legitimate.
    Rank by predecessor count to prove existence, never to choose a policy. -/
theorem coherent_iff (nodes : List X) (covers : ∀ x, x ∈ nodes)
    (edge strict : X → X → Prop) (inc : ∀ x y, strict x y → edge x y) :
    (∃ r, Fits edge strict r) ↔ ∀ x y, strict x y → ¬ Path edge y x := by
  classical
  constructor
  · rintro ⟨r, good⟩ x y lt back
    exact Nat.not_lt_of_ge (path_le good back) (good.2 _ _ lt)
  · intro noBack
    let pred := fun x z => decide (Path edge z x)
    have nested {x y} (e : edge x y) : ∀ z, pred x z → pred y z :=
      fun _ h => decide_eq_true (Path.step (of_decide_eq_true h) e)
    refine ⟨fun x => nodes.countP (pred x), ?_, ?_⟩
    · exact fun x y e => (counts nodes (pred x) (pred y) (nested e)).1
    · intro x y h
      apply (counts nodes (pred x) (pred y) (nested (inc x y h))).2 y (covers y)
      · exact fun back => noBack _ _ h (of_decide_eq_true back)
      · exact decide_eq_true (Path.refl _)

end Coherence
#print axioms Coherence.path_le
#print axioms Coherence.coherent_iff
