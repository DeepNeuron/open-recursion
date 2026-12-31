import Std

/- Histories use coordinates relative to the two predictions at state zero.
   Flipping either bit in both the input and readout preserves all mistakes.
   The encoder and the two hint maps are otherwise arbitrary. -/
namespace Evolution

abbrev Pair := Bool × Bool
abbrev State := Fin 4

structure Table where
  encode : Pair → State
  update : Bool → State → State
  read : State → Pair
  origin : read 0 = (false, false)

def bit (i : Bool) (x : Pair) := if i then x.2 else x.1
def rent (s : State) : Nat := if s = 0 then 0 else 1
def final (p : Table) (i : Bool) (x : Pair) := p.update i (p.encode x)
def guess (p : Table) (i : Bool) (x : Pair) := p.read (final p i x)
def charge (r : Nat) (a b u v : Bool) : Nat :=
  4*r + (if a = u then 0 else 39) + (if b = v then 0 else 2)
def row (p : Table) (i : Bool) (x : Pair) :=
  charge (rent (final p i x)) (bit i x) (bit (!i) x)
    (bit i (guess p i x)) (bit (!i) (guess p i x))
def floorCost (a b : Bool) : Nat := if a then 4 else if b then 2 else 0
def sum4 (f : Pair → Nat) :=
  f (false,false) + f (true,false) + f (false,true) + f (true,true)
def loss (p : Table) :=
  2 * sum4 (fun x => rent (p.encode x)) + sum4 (row p false) + sum4 (row p true)

theorem localPrice (r : Nat) (a b u v : Bool) (hr : r ≤ 1)
    (hz : r = 0 → u = false ∧ v = false) :
    floorCost a b ≤ charge r a b u v ∧
    (charge r a b u v = floorCost a b →
      (r = 0 ↔ a = false) ∧ (r = 1 → a = u ∧ b = v)) := by
  have h : r = 0 ∨ r = 1 := by omega
  rcases h with h | h <;> subst r <;> cases a <;> cases b <;> cases u <;> cases v <;>
    simp_all [charge, floorCost]

theorem exactRead (p : Table) (h : loss p ≤ 26) (i : Bool) (x : Pair) :
    bit i (guess p i x) = bit i x := by
  have bound : row p i x ≤ 26 := by
    unfold loss sum4 at h
    obtain ⟨a,b⟩ := x
    cases i <;> cases a <;> cases b <;> omega
  unfold row charge at bound
  apply Classical.byContradiction
  intro e
  rw [if_neg (Ne.symm e)] at bound
  omega

theorem fullEarly (p : Table) (h : loss p ≤ 26) (x y : Pair)
    (same : p.encode x = p.encode y) : x = y := by
  have both (i : Bool) : bit i x = bit i y := by
    rw [← exactRead p h i x, ← exactRead p h i y]
    simp only [guess, final, same]
  exact Prod.ext (both false) (both true)

theorem earlyCost (p : Table) (h : loss p ≤ 26) :
    3 ≤ sum4 (fun x => rent (p.encode x)) := by
  have unique (x y : Pair) (hx : p.encode x = 0) (hy : p.encode y = 0) :=
    fullEarly p h x y (hx.trans hy.symm)
  have other (x y : Pair) (hx : p.encode x = 0) (ne : x ≠ y) : rent (p.encode y) = 1 :=
    if_neg (fun hy => ne (unique x y hx hy))
  simp only [sum4]
  by_cases a : p.encode (false,false) = 0
  · rw [other _ (true,false) a (by decide), other _ (false,true) a (by decide),
        other _ (true,true) a (by decide)]
    omega
  by_cases b : p.encode (true,false) = 0
  · rw [other _ (false,false) b (by decide), other _ (false,true) b (by decide),
        other _ (true,true) b (by decide)]
    omega
  by_cases c : p.encode (false,true) = 0
  · rw [other _ (false,false) c (by decide), other _ (true,false) c (by decide),
        other _ (true,true) c (by decide)]
    omega
  simp [rent, a, b, c]

theorem point (p : Table) (i : Bool) (x : Pair) :
    floorCost (bit i x) (bit (!i) x) ≤ row p i x ∧
    (row p i x = floorCost (bit i x) (bit (!i) x) →
      (final p i x = 0 ↔ bit i x = false) ∧
      (final p i x ≠ 0 → guess p i x = x)) := by
  have aux := localPrice (rent (final p i x)) (bit i x) (bit (!i) x)
    (bit i (guess p i x)) (bit (!i) (guess p i x))
    (by unfold rent; split <;> decide) (by
      intro e
      have z : final p i x = 0 := by
        by_cases hz : final p i x = 0
        · exact hz
        · simp [rent, hz] at e
      simp [guess, z, p.origin, bit])
  refine ⟨aux.1, fun eq => ?_⟩
  obtain ⟨idle, active⟩ := aux.2 eq
  constructor
  · simpa [rent] using idle
  · intro hn
    have a := active (by simp [rent, hn])
    cases i
    · exact Prod.ext a.1.symm a.2.symm
    · exact Prod.ext a.2.symm a.1.symm

theorem totalBound (p : Table) (h : loss p ≤ 26) :
    loss p = 26 ∧ ∀ i x, row p i x = floorCost (bit i x) (bit (!i) x) := by
  have e := earlyCost p h
  have a := (point p false (false,false)).1
  have b := (point p false (true,false)).1
  have c := (point p false (false,true)).1
  have d := (point p false (true,true)).1
  have f := (point p true (false,false)).1
  have g := (point p true (true,false)).1
  have j := (point p true (false,true)).1
  have k := (point p true (true,true)).1
  simp [bit, floorCost] at a b c d f g j k
  unfold loss sum4 at h ⊢
  unfold sum4 at e
  constructor
  · omega
  · rintro i ⟨x,y⟩
    cases i <;> cases x <;> cases y <;> simp [bit, floorCost] <;> omega

theorem lower (p : Table) : 26 ≤ loss p := by
  by_cases h : loss p ≤ 26
  · rw [(totalBound p h).1]; exact Nat.le_refl _
  · omega

theorem selective (p : Table) (h : loss p = 26) (i : Bool) (x : Pair) :
    (final p i x = 0 ↔ bit i x = false) ∧
    (final p i x ≠ 0 → guess p i x = x) :=
  (point p i x).2 ((totalBound p (Nat.le_of_eq h)).2 i x)

theorem forget (p : Table) (h : loss p = 26) (i : Bool) :
    ∃ x y, p.encode x ≠ p.encode y ∧ final p i x = final p i y ∧
      final p (!i) x ≠ final p (!i) y := by
  let x : Pair := (false,false)
  let y : Pair := (i,!i)
  have sep : bit (!i) x ≠ bit (!i) y := by cases i <;> decide
  refine ⟨x, y, fun e => sep (congrArg _ (fullEarly p (Nat.le_of_eq h) x y e)), ?_, ?_⟩
  · exact ((selective p h i x).1.mpr (by cases i <;> rfl)).trans
      ((selective p h i y).1.mpr (by cases i <;> rfl)).symm
  · intro e
    apply sep
    rw [← exactRead p (Nat.le_of_eq h) (!i) x, ← exactRead p (Nat.le_of_eq h) (!i) y]
    simp only [guess, e]

def witness : Table where
  encode x := if x.2 then (if x.1 then 3 else 2) else (if x.1 then 1 else 0)
  update i s := if (if i then decide (s.val ≥ 2) else decide (s.val % 2 = 1)) then s else 0
  read s := (decide (s.val % 2 = 1), decide (s.val ≥ 2))
  origin := rfl

theorem attained : loss witness = 26 := by decide

#print axioms lower
#print axioms attained
#print axioms fullEarly
#print axioms exactRead
#print axioms selective
#print axioms forget
end Evolution

namespace Evolution

/- Relate the normal form to a raw table whose state zero can predict anything. -/
structure Raw where
  encode : Pair → State
  update : Bool → State → State
  read : State → Pair

def flip (d x : Pair) : Pair := (xor d.1 x.1, xor d.2 x.2)

def normalize (p : Raw) : Table where
  encode x := p.encode (flip (p.read 0) x)
  update := p.update
  read s := flip (p.read 0) (p.read s)
  origin := by simp [flip]

def rawRow (p : Raw) (i : Bool) (x : Pair) : Nat :=
  let s := p.update i (p.encode x)
  charge (rent s) (bit i x) (bit (!i) x) (bit i (p.read s)) (bit (!i) (p.read s))

def rawLoss (p : Raw) :=
  2 * sum4 (fun x => rent (p.encode x)) + sum4 (rawRow p false) + sum4 (rawRow p true)

theorem flipSum (d : Pair) (f : Pair → Nat) :
    sum4 (fun x => f (flip d x)) = sum4 f := by
  obtain ⟨a,b⟩ := d
  cases a <;> cases b <;> simp [sum4, flip] <;> omega

theorem flipCharge (d x y : Pair) (i : Bool) (r : Nat) :
    charge r (bit i x) (bit (!i) x) (bit i (flip d y)) (bit (!i) (flip d y)) =
    charge r (bit i (flip d x)) (bit (!i) (flip d x)) (bit i y) (bit (!i) y) := by
  obtain ⟨a,b⟩ := d
  obtain ⟨c,e⟩ := x
  cases a <;> cases b <;> cases c <;> cases e <;> cases i <;>
    simp [charge, bit, flip]

theorem equivalent (p : Raw) : loss (normalize p) = rawLoss p := by
  have rows (i : Bool) : row (normalize p) i = fun x => rawRow p i (flip (p.read 0) x) := by
    funext x
    exact flipCharge (p.read 0) x (p.read (p.update i (p.encode (flip (p.read 0) x)))) i _
  unfold loss rawLoss
  rw [rows, rows, flipSum, flipSum]
  simp only [normalize]
  rw [flipSum (p.read 0) (fun x => rent (p.encode x))]

theorem unrestricted (p : Raw) : 26 ≤ rawLoss p := by
  rw [← equivalent]
  exact lower _

#print axioms equivalent
#print axioms unrestricted
end Evolution
