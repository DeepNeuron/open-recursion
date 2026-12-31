import Std

namespace Afterlife

/-- The lesson bit is the positive class on equal readings. -/
def compareBits (p a b : Bool) := if a = b then p else !p

def Calibrated (p : Bool) (r : Bool → Bool → Bool) :=
  r false false = p ∧ r false true = !p

def Invariant (r : Bool → Bool → Bool) := ∀ x y, r (!x) (!y) = r x y

theorem lesson (p : Bool) (r : Bool → Bool → Bool) :
    Calibrated p r ∧ Invariant r ↔ r = compareBits p := by
  constructor
  · rintro ⟨⟨a,b⟩,h⟩
    funext x y
    cases x <;> cases y
    · exact a
    · exact b
    · exact (h false true).trans b
    · exact (h false false).trans a
  · rintro rfl
    exact ⟨⟨rfl,rfl⟩,by intro x y; cases x <;> cases y <;> rfl⟩

theorem counterfeit (p : Bool) :
    ∃ r, Calibrated p r ∧ ∀ y, r true y ≠ compareBits p true y := by
  refine ⟨fun _ y => if y then !p else p, ⟨rfl,rfl⟩,?_⟩
  intro y
  cases p <;> cases y <;> decide

variable {X : Type}
abbrev World (X : Type) := X → Bool

def answer (p : Bool) (x y : X) (w : World X) := compareBits p (w x) (w y)

def FixedBy (p : Bool) (x y : X) (seen : X → Prop) (w : World X) :=
  ∀ v, (∀ z, seen z → v z = w z) → answer p x y v = answer p x y w

/-- Exact information condition for any collection of observed coordinates,
    even when the target pair and later lesson are given for free. -/
theorem coverage (p : Bool) (x y : X) (ne : x ≠ y) (seen : X → Prop) (w : World X) :
    FixedBy p x y seen w ↔ seen x ∧ seen y := by
  classical
  constructor
  · intro h
    have flip (a : X) (ha : ¬seen a) := h
      (fun z => if z = a then !(w z) else w z)
      (fun z hz => if_neg (fun e : z = a => ha (e ▸ hz)))
    constructor
    · apply Classical.byContradiction
      intro miss
      have bad := flip x miss
      cases p <;> cases hx : w x <;> cases hy : w y <;>
        simp [answer,compareBits,ne.symm,hx,hy] at bad
    · apply Classical.byContradiction
      intro miss
      have bad := flip y miss
      cases p <;> cases hx : w x <;> cases hy : w y <;>
        simp [answer,compareBits,ne,hx,hy] at bad
  · rintro ⟨sx,sy⟩ v agree
    unfold answer
    rw [agree x sx,agree y sy]

theorem one_read_fails (p : Bool) (x y : X) (ne : x ≠ y) (z : X) (w : World X) :
    ∃ v, v z = w z ∧ answer p x y v ≠ answer p x y w := by
  classical
  apply Classical.byContradiction
  intro bad
  have fixed : FixedBy p x y (fun i => i = z) w :=
    fun v h => Classical.byContradiction (fun no => bad ⟨v,h z rfl,no⟩)
  obtain ⟨a,b⟩ := (coverage p x y ne _ w).mp fixed
  exact ne (a.trans b.symm)

/-- Second query may be chosen after seeing the first result. -/
def transcript (first : X) (next : Bool → X) (w : World X) :=
  (w first,w (next (w first)))

theorem adaptive (p : Bool) (x y : X) (ne : x ≠ y) (a : X) (b : Bool → X)
    (w : World X) :
    (∀ v, transcript a b v = transcript a b w → answer p x y v = answer p x y w) ↔
    (x = a ∨ x = b (w a)) ∧ (y = a ∨ y = b (w a)) := by
  rw [← coverage p x y ne (fun z => z = a ∨ z = b (w a)) w]
  constructor
  · intro h v eq
    apply h
    simp only [transcript,eq a (.inl rfl),eq (b (w a)) (.inr rfl)]
  · intro fixed v eq
    have same : v a = w a := congrArg Prod.fst eq
    have later : v (b (v a)) = w (b (w a)) := congrArg Prod.snd eq
    rw [same] at later
    apply fixed
    rintro z (rfl|e)
    · exact same
    · rw [e]; exact later

end Afterlife
