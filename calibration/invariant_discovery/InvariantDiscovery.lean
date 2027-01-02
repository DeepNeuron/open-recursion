import Std

namespace InvariantDiscovery

variable {X : Type}

-- Each probe encodes relative input order on distinct items. The theorem
-- needs only opposite orientations, so it also holds for linear orders.
abbrev Probe (X : Type) := X → X → Bool

def Oriented (p : Probe X) : Prop := ∀ x y, x ≠ y → p y x = !(p x y)

def output (k : X → Nat) (p : Probe X) (x y : X) : Bool :=
  if k x = k y then p x y else decide (k x < k y)

def SameOrder (k l : X → Nat) : Prop :=
  ∀ x y, k x < k y ↔ l x < l y

def Agrees (ps : Probe X → Prop) (k l : X → Nat) : Prop :=
  ∀ p, ps p → ∀ x y, x ≠ y → output k p x y = output l p x y

def Identifies (ps : Probe X → Prop) : Prop :=
  ∀ k l, Agrees ps k l → SameOrder k l

-- For every ordered pair, some probe puts the second item first.
def Covers (ps : Probe X → Prop) : Prop :=
  ∀ x y, x ≠ y → ∃ p, ps p ∧ p x y = false

theorem read_strict (k : X → Nat) (p : Probe X) (x y : X) (h : p x y = false) :
    output k p x y = true ↔ k x < k y := by
  unfold output
  split <;> simp_all

theorem sufficient (ps : Probe X → Prop) (cover : Covers ps) : Identifies ps := by
  intro k l same x y
  by_cases xy : x = y
  · simp [xy]
  obtain ⟨p, hp, bit⟩ := cover x y xy
  rw [← read_strict k p x y bit, ← read_strict l p x y bit, same p hp x y xy]

-- If x always precedes y, put both below every other item. Either tie them
-- or strictly prefer x. Every observed pair in every probe still agrees.
theorem necessary (ps : Probe X → Prop) (valid : ∀ p, ps p → Oriented p)
    (id : Identifies ps) : Covers ps := by
  classical
  intro x y xy
  apply Classical.byContradiction
  intro gap
  let tie (z : X) := if z = x ∨ z = y then 0 else 2
  let strict (z : X) := if z = x then 0 else if z = y then 1 else 2
  have same : Agrees ps tie strict := by
    intro p hp a b ab
    have bit : p x y = true := by
      cases h : p x y with
      | false => exact (gap ⟨p, hp, h⟩).elim
      | true => rfl
    have rev : p y x = false := by rw [valid p hp x y xy, bit]; rfl
    by_cases ax : a = x <;> by_cases ay : a = y <;>
      by_cases bx : b = x <;> by_cases by' : b = y <;>
        simp_all [output, tie, strict]
  have bad := (id tie strict same x y).mpr (by simp [strict, xy, Ne.symm xy])
  simp [tie] at bad

theorem identifies_iff (ps : Probe X → Prop) (valid : ∀ p, ps p → Oriented p) :
    Identifies ps ↔ Covers ps :=
  ⟨necessary ps valid, sufficient ps⟩

def pair (p q : Probe X) (r : Probe X) := r = p ∨ r = q

theorem pair_iff (p q : Probe X) (hp : Oriented p) (hq : Oriented q) :
    Identifies (pair p q) ↔ ∀ x y, x ≠ y → q x y = !(p x y) := by
  have valid : ∀ r, pair p q r → Oriented r := by
    rintro r (rfl | rfl) <;> assumption
  rw [identifies_iff _ valid]
  constructor
  · intro cover x y xy
    obtain ⟨a, ha, u⟩ := cover x y xy
    obtain ⟨b, hb, v⟩ := cover y x (Ne.symm xy)
    rcases ha with rfl | rfl <;> rcases hb with rfl | rfl <;>
      simp_all [Oriented]
  · intro opp x y xy
    cases h : p x y with
    | false => exact ⟨p, Or.inl rfl, h⟩
    | true => exact ⟨q, Or.inr rfl, by rw [opp x y xy, h]; rfl⟩

theorem tie_iff (k : X → Nat) (p q : Probe X) (x y : X) (flip : q x y = !(p x y)) :
    output k p x y ≠ output k q x y ↔ k x = k y := by
  by_cases e : k x = k y <;> simp [output, e, flip]

-- On a declared family of possible situations, when can behavior settle
-- an obligation? This is about identifiability, not a claim of authority.
theorem intent_iff {W T : Type} (trace : W → T) (required : W → Bool) :
    (∃ planner : T → Bool, ∀ w, planner (trace w) = required w) ↔
    ∀ u v, trace u = trace v → required u = required v := by
  classical
  constructor
  · rintro ⟨planner, h⟩ u v e
    exact (h u).symm.trans ((congrArg planner e).trans (h v))
  · intro h
    let possible (t : T) := ∃ w, trace w = t
    refine ⟨fun t => if p : possible t then required (Classical.choose p) else false, ?_⟩
    intro w
    have p : possible (trace w) := ⟨w, rfl⟩
    simp only [dif_pos p]
    exact h _ w (Classical.choose_spec p)

-- Same implementation in both worlds. In one, ordering is an API guarantee,
-- in the other it is incidental. Even a complete behavior table is identical.
theorem intent_gap {T : Type} (table : T) :
    ¬ ∃ planner : T → Bool, ∀ w : Bool, planner table = w := by
  intro exactPlanner
  have same := (intent_iff (fun _ : Bool => table) id).mp exactPlanner
  exact Bool.noConfusion (same true false rfl)

end InvariantDiscovery
