import Bridge

namespace ExitCover

-- Recipients and places use labels 0,...,n-1. The pair a < b denotes
-- a world where both need a's place. Assignments are chosen after loss.
abbrev Portable := Nat → Bool
abbrev Family := Nat → Nat → Prop

def eligible (a b i : Nat) := if i = b then a else i

def Fits (n a b : Nat) (p : Portable) : Prop :=
  ∃ f : Nat → Nat,
    (∀ i < n, p i = false → f i = eligible a b i) ∧
    (∀ i < n, ∀ j < n, p i = false → p j = false → f i = f j → i = j)

def Works (n : Nat) (g : Family) (p : Portable) : Prop :=
  ∀ a b : Nat, a < b → b < n → g a b → Fits n a b p

def Cover (n : Nat) (g : Family) (p : Portable) : Prop :=
  ∀ a b : Nat, a < b → b < n → g a b → p a = true ∨ p b = true

theorem pair_iff (n a b : Nat) (ab : a < b) (bn : b < n) (p : Portable) :
    Fits n a b p ↔ p a = true ∨ p b = true := by
  constructor
  · rintro ⟨f, use, inj⟩
    by_cases ha : p a = true
    · exact Or.inl ha
    · right
      apply Classical.byContradiction
      intro hb0
      have hb : p b = false := by cases h : p b <;> simp_all
      have ha' : p a = false := by cases h : p a <;> simp_all
      have same : f a = f b := by
        rw [use a (by omega) ha', use b bn hb]
        simp [eligible, Nat.ne_of_lt ab]
      have := inj a (by omega) b bn ha' hb same
      omega
  · intro hit
    refine ⟨eligible a b, fun _ _ _ => rfl, ?_⟩
    intro i _ j _ pi pj eq
    have distinct : ∀ x y, p x = false → p y = false → x = b → y = a → False := by
      rintro x y hx hy rfl rfl
      simp [hx, hy] at hit
    unfold eligible at eq
    split at eq <;> split at eq
    · omega
    · exact False.elim (distinct i j pi pj (by omega) (by omega))
    · exact False.elim (distinct j i pj pi (by omega) (by omega))
    · exact eq

theorem works_iff (n : Nat) (g : Family) (p : Portable) :
    Works n g p ↔ Cover n g p := by
  constructor
  · exact fun h a b ab bn e => (pair_iff n a b ab bn p).mp (h a b ab bn e)
  · exact fun h a b ab bn e => (pair_iff n a b ab bn p).mpr (h a b ab bn e)

-- A cardinality function restricted to the actual population.
def size (p : Portable) : Nat → Nat
  | 0 => 0
  | n+1 => size p n + (if p n then 1 else 0)

def allPairs : Family := fun _ _ => True

theorem all_setups (n : Nat) (p : Portable) (h : ∀ i < n, p i = true) :
    size p n = n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [size, ih (fun i hi => h i (by omega)), h n (by omega)]
    simp

theorem complete_lower (n : Nat) (p : Portable) (ok : Works n allPairs p) :
    n-1 ≤ size p n := by
  rw [works_iff] at ok
  induction n with
  | zero => exact Nat.zero_le _
  | succ n ih =>
    rw [size]
    by_cases h : p n = true
    · have prev := ih (fun a b ab bn e => ok a b ab (by omega) e)
      simp only [h, if_true]
      omega
    · have all : ∀ i < n, p i = true :=
        fun i hi => (ok i n hi (by omega) trivial).resolve_right h
      rw [all_setups n p all]
      omega

theorem complete_upper (n : Nat) :
    ∃ p, Works n allPairs p ∧ size p n = n-1 := by
  refine ⟨fun i => decide (0 < i), (works_iff ..).mpr ?_, ?_⟩
  · intro a b ab _ _
    exact Or.inr (decide_eq_true (by omega))
  · induction n with
    | zero => rfl
    | succ n ih =>
      rw [size, ih]
      simp only [decide_eq_true_eq]
      split <;> omega

theorem informed (n a b : Nat) (ab : a < b) (bn : b < n) :
    (∃ p, Fits n a b p ∧ size p n = 1) ∧ ¬ Fits n a b (fun _ => false) := by
  have count (k : Nat) : size (fun i => decide (i = a)) k = if a < k then 1 else 0 := by
    induction k with
    | zero => simp [size]
    | succ k ih =>
      rw [size, ih]
      simp only [decide_eq_true_eq]
      repeat' first | omega | split
  constructor
  · refine ⟨fun i => decide (i = a), (pair_iff n a b ab bn _).mpr (Or.inl (by simp)), ?_⟩
    rw [count, if_pos (by omega)]
  · rw [pair_iff n a b ab bn]
    simp

-- The bridge funds q named setups. Assignment is additional to capacity.
-- Service and setup cost do not depend on recipient identity.
def Protected (n H c price stock : Nat) (g : Family) (p : Portable) : Prop :=
  ∃ x : Bridge.Plan, Bridge.Legal n H c x ∧ x H = size p n ∧
    Bridge.Funded n H price stock x ∧ Works n g p

theorem protected_iff (n H c price stock : Nat) (g : Family) (p : Portable) :
    Protected n H c price stock g p ↔
    Cover n g p ∧ size p n ≤ n ∧ size p n ≤ c*H ∧
    Bridge.minimum n H c price (size p n) ≤ stock := by
  have splitTest : Protected n H c price stock g p ↔
      Works n g p ∧ Bridge.Handoff n H c price n stock (size p n) := by
    constructor
    · rintro ⟨x, hx, done, paid, w⟩
      exact ⟨w, x, hx, done, paid, by omega⟩
    · rintro ⟨w, x, hx, done, paid, _⟩
      exact ⟨x, hx, done, paid, w⟩
  rw [splitTest, works_iff, Bridge.feasible_iff]
  simp

#print axioms works_iff
#print axioms complete_lower
#print axioms complete_upper
#print axioms informed
#print axioms protected_iff
end ExitCover
