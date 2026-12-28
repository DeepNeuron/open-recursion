import Std

/- Each solution is a function on cell indices. Only its first 81 values matter.
   The pivot heuristic is untrusted. Even a poor pivot cannot authorize a
   truncated search, an omitted branch, or a different completion. -/
namespace Matched

abbrev Grid := Array Nat
def cells := List.range 81
def digits := [1,2,3,4,5,6,7,8,9]
def readAt (g : Grid) (i : Nat) := g[i]?.getD 0
def adjacent (i j : Nat) : Bool :=
  i != j && (i / 9 == j / 9 || i % 9 == j % 9 ||
    (i / 27 == j / 27 && i % 9 / 3 == j % 9 / 3))

def table := (cells.map fun i => cells.filter (adjacent i)).toArray
def peers (i : Nat) := table[i]?.getD []
def Valid (s : Nat → Nat) : Prop :=
  ∀ i ∈ cells, s i ∈ digits ∧ ∀ j ∈ peers i, s i ≠ s j
def Fits (g : Grid) (s : Nat → Nat) : Prop :=
  ∀ j, readAt g j ≠ 0 → readAt g j = s j

def options (g : Grid) (i : Nat) :=
  digits.filter fun d => (peers i).all fun j => readAt g j != d

theorem available {s : Nat → Nat} {g : Grid} (v : Valid s) (e : Fits g s)
    (i : Nat) (hi : i ∈ cells) : s i ∈ options g i := by
  refine List.mem_filter.mpr ⟨(v i hi).1, List.all_eq_true.mpr ?_⟩
  intro j hj
  simp only [bne_iff_ne]
  intro bad
  have nz : s i ≠ 0 := by
    have h := (v i hi).1
    simp [digits] at h
    omega
  exact (v i hi).2 j hj (bad.symm.trans (e j (bad ▸ nz)))

theorem extend {s : Nat → Nat} {g : Grid} (e : Fits g s) (i : Nat) :
    Fits (g.setIfInBounds i (s i)) s := by
  intro j
  by_cases h : i = j
  · subst j
    simp only [readAt, Array.getElem?_setIfInBounds_self]
    split <;> simp
  · simp only [readAt, Array.getElem?_setIfInBounds_ne h]
    exact e j

def pivot (g : Grid) : Option Nat := Id.run do
  let mut best := none
  let mut size := 10
  for i in cells do
    if readAt g i == 0 then
      let n := (options g i).length
      if n ≤ 1 then return some i
      if n < size then
        best := some i
        size := n
  return best

def only (w : Grid) : Nat → Grid → Bool
  | 0, _ => false
  | fuel+1, g =>
    match pivot g with
    | none => cells.all fun i => readAt g i != 0 && readAt g i == readAt w i
    | some i => decide (i ∈ cells) &&
      (options g i).all fun d => only w fuel (g.setIfInBounds i d)

theorem sound {s : Nat → Nat} {w : Grid} (v : Valid s) (n : Nat)
    (g : Grid) (e : Fits g s) (ok : only w n g = true) :
    ∀ i ∈ cells, s i = readAt w i := by
  induction n generalizing g with
  | zero => simp [only] at ok
  | succ n ih =>
    rw [only] at ok
    split at ok
    · intro i hi
      have p := List.all_eq_true.mp ok i hi
      simp only [Bool.and_eq_true, bne_iff_ne, beq_iff_eq] at p
      exact (e i p.1).symm.trans p.2
    · rename_i i _
      have h := Bool.and_eq_true_iff.mp ok
      exact ih _ (extend e i) (List.all_eq_true.mp h.2 _ (available v e i (of_decide_eq_true h.1)))

def witness (g w : Grid) : Bool :=
  cells.all fun i => (options w i).contains (readAt w i) &&
    (readAt g i == 0 || readAt g i == readAt w i)

theorem witness_valid {g w : Grid} (ok : witness g w = true) : Valid (readAt w) := by
  intro i hi
  have p := (Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok i hi)).1
  have h := List.mem_filter.mp (List.contains_iff_mem.mp p)
  exact ⟨h.1, fun j hj => Ne.symm (bne_iff_ne.mp (List.all_eq_true.mp h.2 j hj))⟩

theorem pair {g w : Grid} {i d n : Nat} (hi : i ∈ cells) (sz : g.size = 81)
    (ok : witness g w = true) (one : only w n g = true) (wrong : d ≠ readAt w i) :
    (∃ s, Valid s ∧ Fits g s ∧ s i = readAt w i) ∧
    (¬ ∃ s, Valid s ∧ Fits g s ∧ s i = d) := by
  constructor
  · refine ⟨readAt w, witness_valid ok, ?_, rfl⟩
    intro j hj
    have mem : j ∈ cells := by
      apply Classical.byContradiction
      intro h
      simp [cells] at h
      simp [readAt, Array.getElem?_eq_none (show g.size ≤ j by omega)] at hj
    have p := (Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok j mem)).2
    simpa [hj] using p
  · rintro ⟨s, v, e, he⟩
    exact wrong (he.symm.trans (sound v n g e one i hi))

#print axioms pair
end Matched
