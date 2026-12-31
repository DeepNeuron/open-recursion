import Wisdom

namespace Wisdom

/-- The fixed reference is a vertex. Edges to it are absolute readings.
    Multiple reports on the same pair are allowed. -/
abbrev Edges (V : Type) := V → V → Bool → Prop
variable {V G : Type} (root : V) (E : Edges V)

def Fits (v : V → Bool) :=
  v root = false ∧ ∀ x y b, E x y b → (v x ^^ v y) = b

inductive Linked : V → V → Prop
  | refl (x) : Linked x x
  | edge {x y b} : E x y b → Linked x y
  | sym {x y} : Linked x y → Linked y x
  | chain {x y z} : Linked x y → Linked y z → Linked x z

theorem changes {u v : V → Bool} (hu : Fits root E u) (hv : Fits root E v)
    {x y : V} (path : Linked E x y) : mix u v x = mix u v y := by
  induction path with
  | refl => rfl
  | @edge x y b e =>
    have eq := (hu.2 x y b e).trans (hv.2 x y b e).symm
    unfold mix
    revert eq
    generalize u x = a, u y = c, v x = d, v y = f
    cases a <;> cases c <;> cases d <;> cases f <;> decide
  | sym _ ih => exact ih.symm
  | chain _ _ ih jh => exact ih.trans jh

theorem flip {u : V → Bool} (hu : Fits root E u) (f : V → Bool)
    (pin : f root = false) (constant : ∀ x y, Linked E x y → f x = f y) :
    Fits root E (mix u f) := by
  refine ⟨by simp [mix,hu.1,pin], ?_⟩
  intro x y b e
  rw [← hu.2 x y b e]
  unfold mix
  rw [constant x y (.edge e)]
  generalize u x = a, u y = c, f y = d
  cases a <;> cases c <;> cases d <;> decide

/-- Given one solution, every solution is a component-wise flip. -/
theorem all_solutions {u : V → Bool} (hu : Fits root E u) (v : V → Bool) :
    Fits root E v ↔ ∃ f, f root = false ∧
      (∀ x y, Linked E x y → f x = f y) ∧ v = mix u f := by
  constructor
  · intro hv
    refine ⟨mix u v, by simp [mix,hu.1,hv.1], fun _ _ e => changes root E hu hv e, ?_⟩
    funext x
    simp [mix]
  · rintro ⟨f,pin,h,rfl⟩
    exact flip root E hu f pin h

/-- Sharp criterion within a single coherent remainder. -/
theorem determined {u : V → Bool} (hu : Fits root E u) (x : V) :
    (∀ v, Fits root E v → v x = u x) ↔ Linked E x root := by
  constructor
  · intro unique
    classical
    by_cases path : Linked E x root
    · exact path
    let f := fun y => decide (Linked E x y)
    have same : ∀ a b, Linked E a b → f a = f b := by
      intro a b ab
      have iffPath : Linked E x a ↔ Linked E x b :=
        ⟨fun h => .chain h ab, fun h => .chain h (.sym ab)⟩
      simp [f, iffPath]
    have other := flip root E hu f (by simp [f,path]) same
    have bad := unique _ other
    simp [mix, f, Linked.refl] at bad
  · intro path v hv
    have eq := changes root E hu hv path
    simp [mix,hu.1,hv.1] at eq
    exact eq.symm

/-- An archive grouped by provenance. Each deletion must remove the
    whole group everywhere. Contradictory remainders need no special case. -/
def allowed (records : G → Edges V) (budget : (G → Prop) → Prop) (v : V → Bool) :=
  ∃ drop, budget drop ∧ Fits root (fun x y b => ∃ g, ¬ drop g ∧ records g x y b) v

theorem budget_monotone (records : G → Edges V) {small large : (G → Prop) → Prop}
    (le : ∀ drop, small drop → large drop) {v : V → Bool}
    (h : allowed root records small v) : allowed root records large v := by
  obtain ⟨d,a,f⟩ := h
  exact ⟨d,le d a,f⟩

end Wisdom
