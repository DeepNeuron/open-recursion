import Std

/- Integer states on the nonnegative quadrant, exact initial calibration.
   A probe reads the magnitude of instantaneous deceleration, not a trajectory. -/
namespace AGPI001

inductive Law where
  | ll | lq | cl | cq
  deriving DecidableEq, Repr, Inhabited

open Law
abbrev State := Nat × Nat

def force (w : Law) (s : State) : Nat :=
  match w with
  | ll => s.1 + s.2
  | lq => s.1 + s.2^2
  | cl => s.1^3 + s.2
  | cq => s.1^3 + s.2^2

def Fits (e a y : Nat) : Prop := y ≤ a+e ∧ a ≤ y+e

def Apart (e a b : Nat) : Prop := a + 2*e < b ∨ b + 2*e < a
instance (e a b : Nat) : Decidable (Apart e a b) := by unfold Apart; infer_instance

theorem threshold (e a b : Nat) :
    Apart e a b ↔ ¬ ∃ y, Fits e a y ∧ Fits e b y := by
  unfold Apart Fits
  constructor
  · rintro h ⟨y, ha, hb⟩
    omega
  · intro h
    by_cases hab : a ≤ b
    · by_cases gap : a + 2*e < b
      · exact .inl gap
      · exact (h ⟨a+e, by omega⟩).elim
    · by_cases gap : b + 2*e < a
      · exact .inr gap
      · exact (h ⟨b+e, by omega⟩).elim

def Separates (e : Nat) (plan : List State) : Prop :=
  ∀ u v : Law, u ≠ v → ∃ s ∈ plan, Apart e (force u s) (force v s)

theorem sound {e : Nat} {plan : List State} (h : Separates e plan)
    (u v : Law) (y : State → Nat)
    (hu : ∀ s ∈ plan, Fits e (force u s) (y s))
    (hv : ∀ s ∈ plan, Fits e (force v s) (y s)) : u = v := by
  apply Classical.byContradiction
  intro ne
  obtain ⟨s, hs, gap⟩ := h u v ne
  exact (threshold ..).mp gap ⟨y s, hu s hs, hv s hs⟩

def A : State := (2,1)
def B : State := (1,3)
def C : State := (2,2)
def D : State := (2,3)

theorem passive (w : Law) :
    [force w (0,1), force w (1,0), force w (1,1)] = [1,1,2] := by
  cases w <;> decide

theorem zero_fails (e : Nat) : ¬ Separates e [] := by
  intro h
  simpa using h ll lq (by decide)

theorem exact_one : Separates 0 [C] := by
  intro u v
  cases u <;> cases v <;> decide

-- All singletons on the entire 3 by 4 integer grid, including unoffered ones.
def grid (i : Fin 3) (j : Fin 4) : State := (i.val,j.val)

theorem exact_unique_grid (i : Fin 3) (j : Fin 4)
    (h : Separates 0 [grid i j]) : grid i j = C := by
  have check : ∀ a : Fin 3, ∀ b : Fin 4,
      Apart 0 (force ll (grid a b)) (force lq (grid a b)) →
      Apart 0 (force ll (grid a b)) (force cl (grid a b)) →
      Apart 0 (force lq (grid a b)) (force cl (grid a b)) →
      grid a b = C := by decide
  have one (u v : Law) (ne : u ≠ v) :
      Apart 0 (force u (grid i j)) (force v (grid i j)) := by
    simpa using h u v ne
  exact check i j (one ll lq (by decide)) (one ll cl (by decide))
    (one lq cl (by decide))

theorem noisy_lower (i : Fin 3) (j : Fin 4) (e : Nat) (pos : 1 ≤ e) :
    ¬ Separates e [grid i j] := by
  have check : ∀ a : Fin 3, ∀ b : Fin 4,
      ¬ (Apart 1 (force ll (grid a b)) (force lq (grid a b)) ∧
         Apart 1 (force ll (grid a b)) (force cl (grid a b)) ∧
         Apart 1 (force lq (grid a b)) (force cl (grid a b))) := by decide
  intro h
  have one (u v : Law) (ne : u ≠ v) :
      Apart 1 (force u (grid i j)) (force v (grid i j)) := by
    have g : Apart e (force u (grid i j)) (force v (grid i j)) := by
      simpa using h u v ne
    unfold Apart at *
    omega
  exact check i j ⟨one ll lq (by decide), one ll cl (by decide), one lq cl (by decide)⟩

theorem noisy_upper (e : Nat) (small : e ≤ 2) : Separates e [A,B] := by
  have two : Separates 2 [A,B] := by
    intro u v
    cases u <;> cases v <;> decide
  intro u v ne
  obtain ⟨s, mem, gap⟩ := two u v ne
  refine ⟨s, mem, ?_⟩
  unfold Apart at *
  omega

-- For error 3, an adversary can answer every possible adaptive probe identically.
def common (s : State) := s.1 + (s.2 + s.2^2) / 2

theorem common_oracle (i : Fin 3) (j : Fin 4) (e : Nat) (big : 3 ≤ e) :
    Fits e (force ll (grid i j)) (common (grid i j)) ∧
    Fits e (force lq (grid i j)) (common (grid i j)) := by
  have check : ∀ a : Fin 3, ∀ b : Fin 4,
      let s := grid a b
      (common s ≤ force ll s + 3 ∧ force ll s ≤ common s + 3) ∧
      (common s ≤ force lq s + 3 ∧ force lq s ≤ common s + 3) := by decide
  have h := check i j
  dsimp only at h
  unfold Fits
  omega

theorem bigger_menu : Separates 1 [(2,4)] := by
  intro u v
  cases u <;> cases v <;> decide

-- x + v plus x(x-1)(x-2), written with truncated natural subtraction.
def fifth (s : State) := force ll s + s.1 * (s.1-1) * (s.1-2)

theorem omitted_mechanism :
    (∀ i : Fin 3, ∀ j : Fin 4, fifth (grid i j) = force ll (grid i j)) ∧
    fifth (3,2) = 11 ∧ force ll (3,2) = 5 := by decide

-- Even an algorithm with access to the entire noisy response function
-- cannot be uniformly correct. This subsumes adaptive and repeated queries.
abbrev Sensor := Fin 3 → Fin 4 → Nat
def Consistent (e : Nat) (w : Law) (f : Sensor) :=
  ∀ i j, Fits e (force w (grid i j)) (f i j)

theorem impossible (e : Nat) (big : 3 ≤ e) :
    ¬ ∃ recover : Sensor → Law, ∀ w f, Consistent e w f → recover f = w := by
  rintro ⟨recover, good⟩
  let f : Sensor := fun i j => common (grid i j)
  have h₁ := good ll f (fun i j => (common_oracle i j e big).1)
  have h₂ := good lq f (fun i j => (common_oracle i j e big).2)
  exact Law.noConfusion (h₁.symm.trans h₂)

-- At radius 1 two individually ambiguous mixed readings can work together.
-- At radius 2 they fail, although the orthogonal pair A,B still works.
theorem mixed_pair : Separates 1 [C,D] ∧ ¬ Separates 2 [C,D] := by
  constructor
  · intro u v
    cases u <;> cases v <;> decide
  · intro h
    have h' := h lq cl (by decide)
    have bad : ¬ ∃ s ∈ [C,D], Apart 2 (force lq s) (force cl s) := by decide
    exact bad h'

#print axioms impossible
#print axioms mixed_pair
#print axioms threshold
#print axioms sound
#print axioms passive
#print axioms zero_fails
#print axioms exact_one
#print axioms exact_unique_grid
#print axioms noisy_lower
#print axioms noisy_upper
#print axioms common_oracle
#print axioms bigger_menu
#print axioms omitted_mechanism
end AGPI001
