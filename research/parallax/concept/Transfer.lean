import Std

namespace Transfer
variable {C : Type}

def Admissible (rel : C → C → Prop) (anchor : C → Prop) (values f : C → Bool) :=
  (∀ x y, rel x y → f x = f y) ∧ ∀ x, anchor x → f x = values x

/-- For consistent binary labels the answer is unique iff every orbit
    has an anchor. A missed orbit can be complemented as a whole. -/
theorem unique_iff {rel : C → C → Prop} (eq : Equivalence rel)
    (anchor : C → Prop) (values : C → Bool)
    (consistent : ∃ f, Admissible rel anchor values f) :
    (∀ f g, Admissible rel anchor values f → Admissible rel anchor values g → f = g)
      ↔ ∀ x, ∃ y, rel x y ∧ anchor y := by
  classical
  constructor
  · intro unique x
    obtain ⟨f,h⟩ := consistent
    apply Classical.byContradiction
    intro miss
    let g := fun y => if rel x y then !(f y) else f y
    have same : f = g := by
      apply unique f g h
      constructor
      · intro i j e
        have iff : rel x i ↔ rel x j := ⟨fun a => eq.trans a e,fun b => eq.trans b (eq.symm e)⟩
        simp only [g,iff,h.1 i j e]
      · intro i a
        have n : ¬ rel x i := fun e => miss ⟨i,e,a⟩
        simp [g,n,h.2 i a]
    have impossible : f x = !(f x) := by simpa [g,eq.refl x] using congrFun same x
    cases v : f x <;> simp [v] at impossible
  · intro covered f g h k
    funext x
    obtain ⟨y,r,a⟩ := covered x
    exact (h.1 x y r).trans ((h.2 y a).trans ((k.2 y a).symm.trans (k.1 x y r).symm))

abbrev Point := Fin 3 × Fin 3
def together (u v : Point) := (u.1 = u.2 ↔ v.1 = v.2)
def anchored (x : Point) := x = (0,0) ∨ x = (0,1)
def unequal (x : Point) := decide (x.1 ≠ x.2)
def directed (x : Point) := decide (x.2 = x.1 + 1)

/- Simultaneous arbitrary permutations preserve the equality pattern.
    On three symbols all ordered distinct pairs are connected. -/
set_option maxHeartbeats 1000000 in
theorem orbits (x y : Point) :
    together x y ↔ ∃ a b : Fin 3, a ≠ 0 ∧
      a * x.1 + b = y.1 ∧ a * x.2 + b = y.2 := by
  rcases x with ⟨i,j⟩
  rcases y with ⟨k,l⟩
  revert i j k l
  unfold together
  have empty (P : Fin 0 → Prop) : (∃ i, P i) ↔ False := ⟨fun ⟨i,_⟩ => Fin.elim0 i,False.elim⟩
  simp only [Fin.exists_fin_succ, empty, or_false]
  decide

theorem anchored_rule (f : Point → Bool)
    (h : Admissible together anchored unequal f) : f = unequal := by
  funext x
  by_cases e : x.1 = x.2
  · have r : together x (0,0) := by simp [together,e]
    exact (h.1 x (0,0) r).trans ((h.2 _ (Or.inl rfl)).trans (by simp [unequal,e]))
  · have r : together x (0,1) := by simp [together,e]
    exact (h.1 x (0,1) r).trans ((h.2 _ (Or.inr rfl)).trans (by simp [unequal,e]))

theorem wrong_symmetry :
    (∀ x, anchored x → directed x = unequal x) ∧ directed (1,0) ≠ unequal (1,0) := by
  constructor
  · rintro x (rfl|rfl) <;> decide
  · decide

end Transfer
