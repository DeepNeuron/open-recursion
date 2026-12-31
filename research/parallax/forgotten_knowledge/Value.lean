import Std

namespace Forgotten

/-- In each cell record the numbers requiring action one and action zero.
    Any such split can be realized by labelling that many distinct rows. -/
structure Cell where
  yes : Nat
  no : Nat

def size (c : Cell) := c.yes + c.no

def positive : List Cell → Nat
  | [] => 0
  | c :: cs => c.yes + positive cs

def errors : List Cell → Nat
  | [] => 0
  | c :: cs => min c.yes c.no + errors cs

def expense : List Cell → List Bool → Nat
  | [], _ => 0
  | c :: cs, [] => c.yes + expense cs []
  | c :: cs, b :: bs => (if b then c.no else c.yes) + expense cs bs

def calibrate (cs : List Cell) := cs.map fun c => decide (c.no < c.yes)

theorem optimal (cs : List Cell) (policy : List Bool) :
    errors cs ≤ expense cs policy := by
  induction cs generalizing policy with
  | nil => exact Nat.le_refl _
  | cons c cs ih =>
    cases policy with
    | nil => exact Nat.add_le_add (Nat.min_le_left _ _) (ih [])
    | cons b bs =>
      cases b
      · exact Nat.add_le_add (Nat.min_le_left _ _) (ih bs)
      · exact Nat.add_le_add (Nat.min_le_right _ _) (ih bs)

theorem achieved (cs : List Cell) : expense cs (calibrate cs) = errors cs := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    simp only [calibrate, List.map_cons, expense, decide_eq_true_eq, errors] at *
    rw [ih]
    split <;> omega

def capacity : List Nat → Nat
  | [] => 0
  | n :: ns => n/2 + capacity ns

def oddCount : List Nat → Nat
  | [] => 0
  | n :: ns => n%2 + oddCount ns

theorem partition (ns : List Nat) :
    2 * capacity ns + oddCount ns = ns.sum := by
  induction ns with
  | nil => rfl
  | cons n ns ih =>
    simp only [capacity, oddCount, List.sum_cons]
    omega

def worst (ns : List Nat) (p : Nat) := min (min p (ns.sum - p)) (capacity ns)

theorem limits (cs : List Cell) :
    errors cs ≤ positive cs ∧ errors cs + positive cs ≤ (cs.map size).sum ∧
    errors cs ≤ capacity (cs.map size) := by
  induction cs with
  | nil => exact ⟨Nat.le_refl _,Nat.le_refl _,Nat.le_refl _⟩
  | cons c cs ih =>
    simp only [errors, positive, List.map_cons, List.sum_cons, capacity, size]
    omega

theorem upper (cs : List Cell) :
    errors cs ≤ worst (cs.map size) (positive cs) := by
  have h := limits cs
  unfold worst
  omega

def Attain (ns : List Nat) (p e : Nat) :=
  ∃ cs : List Cell, cs.map size = ns ∧ positive cs = p ∧ errors cs = e

theorem extend {ns : List Nat} {p e n a : Nat} (h : Attain ns p e) (ha : a ≤ n) :
    Attain (n :: ns) (a+p) (min a (n-a) + e) := by
  obtain ⟨cs, shape, pos, err⟩ := h
  refine ⟨⟨a,n-a⟩ :: cs, ?_, ?_, ?_⟩ <;>
    simp [size,positive,errors,shape,pos,err,ha]

/-- Fill up to half of each cell with positives. -/
theorem low (ns : List Nat) (p : Nat) (small : p ≤ capacity ns) :
    Attain ns p p := by
  induction ns generalizing p with
  | nil =>
    simp [capacity] at small
    exact ⟨[],rfl,small.symm,small.symm⟩
  | cons n ns ih =>
    rw [capacity] at small
    let a := min p (n/2)
    have h := extend (ih (p-a) (by omega)) (show a ≤ n by omega)
    have eq : min a (n-a) = a := by omega
    rwa [eq, show a+(p-a) = p by omega] at h

/-- Between the two extremes, assign the spare seats in odd cells
    to either class while leaving every cell as close to tied as possible. -/
theorem middle (ns : List Nat) (p : Nat) (lo : capacity ns ≤ p)
    (hi : p + capacity ns ≤ ns.sum) : Attain ns p (capacity ns) := by
  induction ns generalizing p with
  | nil =>
    simp [capacity] at hi
    exact ⟨[],rfl,hi.symm,rfl⟩
  | cons n ns ih =>
    simp only [capacity, List.sum_cons] at lo hi ⊢
    have room := partition ns
    let a := min (n - n/2) (p - capacity ns)
    have h := extend (ih (p-a) (by omega) (by omega)) (show a ≤ n by omega)
    rwa [show min a (n-a) = n/2 by omega, show a+(p-a) = p by omega] at h

def swap (c : Cell) : Cell := ⟨c.no,c.yes⟩

theorem symmetry (cs : List Cell) :
    (cs.map swap).map size = cs.map size ∧
    positive (cs.map swap) + positive cs = (cs.map size).sum ∧
    errors (cs.map swap) = errors cs := by
  induction cs with
  | nil => exact ⟨rfl,rfl,rfl⟩
  | cons c cs ih =>
    simp only [List.map_cons, List.sum_cons, size, positive, errors, swap]
    exact ⟨by rw [ih.1, Nat.add_comm c.no], by omega, by omega⟩

theorem sharp (ns : List Nat) (p : Nat) (feasible : p ≤ ns.sum) :
    Attain ns p (worst ns p) := by
  have part := partition ns
  unfold worst
  by_cases sm : p ≤ capacity ns
  · rw [show min (min p (ns.sum - p)) (capacity ns) = p by omega]
    exact low ns p sm
  by_cases hi : p + capacity ns ≤ ns.sum
  · rw [show min (min p (ns.sum - p)) (capacity ns) = capacity ns by omega]
    exact middle ns p (by omega) hi
  obtain ⟨cs, shape, pos, err⟩ := low ns (ns.sum - p) (by omega)
  obtain ⟨a,b,c⟩ := symmetry cs
  rw [shape] at a b
  exact ⟨cs.map swap, a, by omega, by omega⟩

/-- This is a number of errors avoided, not a fraction or expectation. -/
def gain (ns : List Nat) (p : Nat) := min p (ns.sum - p) - worst ns p

theorem balanced (ns : List Nat) (p : Nat) (even : ns.sum = 2*p) :
    2 * gain ns p = oddCount ns := by
  have h := partition ns
  unfold gain worst
  omega

end Forgotten
