import Init

namespace Instrument
variable {P : Type}

-- A key determines an order by sorting. Equal keys may be refined arbitrarily.
-- d is twice the magnitude radius in nominal units.
def Respects (x : P → Nat) (d : Nat) (k : P → Nat) : Prop :=
  ∀ i j, x i + d < x j → k i < k j

def Opposed (x y : P → Nat) (d : Nat) : Prop :=
  ∃ i j, x i + d < x j ∧ y j + d < y i

-- No exponential enumeration of orders is required. Addition supplies a
-- common sorting key whenever there is no opposing pair of forced comparisons.
theorem commonKey (x y : P → Nat) (d : Nat) :
    (∃ k, Respects x d k ∧ Respects y d k) ↔ ¬ Opposed x y d := by
  constructor
  · rintro ⟨k, hx, hy⟩ ⟨i, j, a, b⟩
    have := hx i j a
    have := hy j i b
    omega
  · intro h
    refine ⟨fun i => x i + y i, ?_, ?_⟩
    · intro i j a
      have b : ¬ y j + d < y i := fun b => h ⟨i,j,a,b⟩
      change x i + y i < x j + y j
      omega
    · intro i j b
      have a : ¬ x j + d < x i := fun a => h ⟨j,i,a,b⟩
      change x i + y i < x j + y j
      omega

-- z is a vector of perturbed magnitudes in doubled units.
def Fits (x : P → Nat) (d : Nat) (z : P → Nat) : Prop :=
  ∀ i, 2*x i ≤ z i + d ∧ z i ≤ 2*x i + d

def Ordered (k z : P → Nat) : Prop :=
  ∀ i j, k i ≤ k j → z i ≤ z j

theorem necessary (x k z : P → Nat) (d : Nat) (fits : Fits x d z)
    (sorted : Ordered k z) : Respects x d k := by
  intro i j sep
  have a := fits i
  have b := fits j
  have h := sorted j i
  omega

-- Prefix maximum of the lower endpoints, clipped at zero by Nat subtraction.
def floorAt (x k : P → Nat) (d : Nat) (i : P) : List P → Nat
  | [] => 0
  | p :: ps => max (if k p ≤ k i then 2*x p - d else 0) (floorAt x k d i ps)

theorem lower (x k : P → Nat) (d : Nat) (i : P) (ps : List P) (mem : i ∈ ps) :
    2*x i ≤ floorAt x k d i ps + d := by
  induction ps with
  | nil => simp at mem
  | cons p ps ih =>
    rw [floorAt]
    rcases List.mem_cons.mp mem with rfl | inside
    · simp only [Nat.le_refl, if_true]
      omega
    · have := ih inside
      omega

theorem upper (x k : P → Nat) (d : Nat) (ok : Respects x d k) (i : P)
    (ps : List P) : floorAt x k d i ps ≤ 2*x i + d := by
  induction ps with
  | nil => simp [floorAt]
  | cons p ps ih =>
    have h := ok i p
    rw [floorAt]
    split <;> omega

theorem monotoneFloor (x k : P → Nat) (d : Nat) (ps : List P) :
    Ordered k (fun i => floorAt x k d i ps) := by
  intro i j le
  change floorAt x k d i ps ≤ floorAt x k d j ps
  induction ps with
  | nil => simp [floorAt]
  | cons p ps ih =>
    rw [floorAt, floorAt]
    split <;> split <;> omega

theorem feasibleIff (x k : P → Nat) (d : Nat) (ps : List P) (full : ∀ i, i ∈ ps) :
    (∃ z, Fits x d z ∧ Ordered k z) ↔ Respects x d k := by
  constructor
  · rintro ⟨z, h, s⟩
    exact necessary x k z d h s
  · intro h
    exact ⟨_, fun i => ⟨lower x k d i ps (full i), upper x k d h i ps⟩,
      monotoneFloor x k d ps⟩

#print axioms commonKey
#print axioms necessary
#print axioms lower
#print axioms upper
#print axioms monotoneFloor
#print axioms feasibleIff
end Instrument
