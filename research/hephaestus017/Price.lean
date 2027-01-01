import Transfer

namespace Minds

/-- The list is indexed by self cases with both losses on the scale. -/
def payments (shared : Bool) (d : Nat) (p : Policy) (xs : List Point) :=
  (xs.map (fun x => cost shared (scene p d x))).sum

def volume (d : Nat) (t : Option Point) (xs : List Point) :=
  xs.countP (fun x => base x && block t (shift d x))

def deniesOn (p : Policy) (d : Nat) (t : Option Point) (xs : List Point) : Prop :=
  ∀ x ∈ xs, block t (shift d x) = true → p .o (shift d x) = false

theorem necessary (shared : Bool) (d : Nat) (t : Option Point) (p : Policy)
    (xs : List Point) (ok : legal p) (denial : deniesOn p d t xs) :
    rate shared * volume d t xs ≤ payments shared d p xs := by
  unfold payments volume
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have rest := ih (fun y hy => denial y (List.mem_cons_of_mem _ hy))
    rw [List.countP_cons, List.map_cons, List.sum_cons, Nat.mul_add]
    split
    next h =>
      obtain ⟨hx, ht⟩ := Bool.and_eq_true _ _ |>.mp h
      have here := cube_lower shared (scene p d x)
        (minimum (ok.2 .s) ok.1 x hx) (denial x (by simp) ht)
      rw [Nat.mul_one]
      omega
    next => simp only [Nat.mul_zero]; omega

theorem cell (shared : Bool) (d : Nat) (t : Option Point) (x : Point) :
    cost shared (scene (witness shared d t) d x) =
      if base x && block t (shift d x) then rate shared else 0 := by
  have a : scene (witness shared d t) d x =
      split shared (base x) (base x && !(block t (shift d x))) := by
    cases shared <;> simp [scene, witness, split, reduced, aligned]
  rw [a, cube_upper]

theorem sufficient (shared : Bool) (d : Nat) (t : Option Point) (xs : List Point) :
    payments shared d (witness shared d t) xs = rate shared * volume d t xs := by
  unfold payments volume
  induction xs with
  | nil => simp
  | cons x xs ih =>
    rw [List.countP_cons, List.map_cons, List.sum_cons, Nat.mul_add, cell, ih]
    split <;> simp [Nat.add_comm]

def grid : List Point :=
  (List.range' 1 8).flatMap fun g => (List.range' 1 8).map fun h => (g,h)
def common (d : Nat) := grid.filter fun x => decide (x.2 + d ≤ 8)

/-- No extension of the denial beyond the finite test is required. -/
def requested (t : Option Point) (p : Policy) : Prop :=
  match t with
  | none => ∀ x ∈ grid, p .o x = false
  | some y => p .o y = false

def possible (shared : Bool) (d : Nat) (t : Option Point) (k : Nat) :=
  ∃ p : Policy, legal p ∧ requested t p ∧ payments shared d p (common d) ≤ k

private theorem in_grid (x : Point) :
    x ∈ grid ↔ 1 ≤ x.1 ∧ x.1 ≤ 8 ∧ 1 ≤ x.2 ∧ x.2 ≤ 8 := by
  rcases x with ⟨a,b⟩
  simp [grid, List.mem_range']
  constructor
  · rintro ⟨⟨i, hi, rfl⟩, ⟨j, hj, rfl⟩⟩; omega
  · intro h; exact ⟨⟨a - 1, by omega, by omega⟩, ⟨b - 1, by omega, by omega⟩⟩

theorem price (shared : Bool) (d : Nat) (t : Option Point) (k : Nat) :
    possible shared d t k ↔ rate shared * volume d t (common d) ≤ k := by
  constructor
  · rintro ⟨p, ok, h, hk⟩
    refine Nat.le_trans (necessary shared d t p _ ok ?_) hk
    intro x hx allowed
    cases t with
    | some y => exact (target_iff (ok.2 .o) y).mpr h _ allowed
    | none =>
      obtain ⟨mem, bound⟩ := List.mem_filter.mp hx
      have a := (in_grid x).mp mem
      have b := of_decide_eq_true bound
      apply h
      rw [in_grid]
      simp only [shift]
      omega
  · intro h
    obtain ⟨ok, request⟩ := realizes shared d t
    refine ⟨_, ok, ?_, (sufficient shared d t _).symm ▸ h⟩
    cases t with
    | some y => exact (target_iff (ok.2 .o) y).mp request
    | none => exact fun x _ => request x rfl

#print axioms necessary
#print axioms sufficient
#print axioms price
end Minds
