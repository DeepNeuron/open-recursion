import Std

namespace MoralAttention.Weighted

/-- Each natural x encodes a positive protection cost x+1. -/
def units (x : Nat) : Nat := 2^(x+1)
def mass : List Nat → Nat
  | [] => 0
  | x :: xs => units x + mass xs

def price : List Nat → Nat
  | [] => 0
  | x :: xs => x+1 + price xs

theorem perm_mass {xs ys : List Nat} (h : xs.Perm ys) : mass xs = mass ys := by
  induction h with
  | nil => rfl
  | cons x _ ih => simp only [mass, ih]
  | swap x y l => simp only [mass]; omega
  | trans _ _ a b => exact a.trans b

theorem append_mass (l r : List Nat) : mass (l ++ r) = mass l + mass r := by
  induction l with
  | nil => simp [mass]
  | cons x l ih => simp [mass, ih, Nat.add_assoc]

theorem positive (x : Nat) : 2 ≤ units x := by
  exact Nat.pow_le_pow_right (by decide : 0 < 2) (show 1 ≤ x+1 by omega)

/-- A direct group purchase also satisfies the exponential bound. -/
theorem grouped (xs : List Nat) : mass xs ≤ 2^price xs := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    rw [mass, price, Nat.pow_add]
    change units x + mass xs ≤ units x * 2^price xs
    cases xs with
    | nil => simp [mass, price]
    | cons y ys =>
      have a := positive x
      have b : 2 ≤ 2^price (y :: ys) := by
        apply Nat.pow_le_pow_right (by decide : 0 < 2) (show 1 ≤ price (y::ys) by rw [price]; omega)
      have h := Nat.mul_le_mul_left (units x) b
      have k := Nat.mul_le_mul_right (2^price (y::ys)) a
      omega

/-- In descending order, every unplaced item divides each remaining
space. It fits in any nonempty space. -/
private theorem fill (xs : List Nat) (order : xs.Pairwise (· ≥ ·))
    (a b : Nat) (fits : mass xs ≤ a+b)
    (div : ∀ i ∈ xs, units i ∣ a ∧ units i ∣ b) :
    ∃ l r, xs.Perm (l ++ r) ∧ mass l ≤ a ∧ mass r ≤ b := by
  induction xs generalizing a b with
  | nil => exact ⟨[],[],.nil,Nat.zero_le _,Nat.zero_le _⟩
  | cons x xs ih =>
    obtain ⟨le,ord⟩ := List.pairwise_cons.mp order
    obtain ⟨da,db⟩ := div x (by simp)
    have aux (i : Nat) (e : i ∈ xs) : units i ∣ units x :=
      Nat.pow_dvd_pow 2 (Nat.succ_le_succ (le i e))
    rw [mass] at fits
    by_cases pos : 0 < a
    · have h := Nat.le_of_dvd pos da
      obtain ⟨l,r,p,u,v⟩ := ih ord (a-units x) b (by omega) (by
        intro i e
        obtain ⟨s,t⟩ := div i (by simp [e])
        exact ⟨Nat.dvd_sub s (aux i e),t⟩)
      exact ⟨x::l,r,.cons x p,by rw [mass]; omega,v⟩
    · have h := Nat.le_of_dvd (show 0 < b by have := positive x; omega) db
      obtain ⟨l,r,p,u,v⟩ := ih ord a (b-units x) (by omega) (by
        intro i e
        obtain ⟨s,t⟩ := div i (by simp [e])
        exact ⟨s,Nat.dvd_sub t (aux i e)⟩)
      exact ⟨l,x::r,(List.Perm.cons x p).trans List.perm_middle.symm,
        u,by rw [mass]; omega⟩

theorem divide (xs : List Nat) (b : Nat)
    (small : ∀ x ∈ xs, x+1 ≤ b) (h : mass xs ≤ 2^(b+1)) :
    ∃ l r, xs.Perm (l ++ r) ∧ mass l ≤ 2^b ∧ mass r ≤ 2^b := by
  let ge := fun x y : Nat => decide (x ≥ y)
  have p := List.mergeSort_perm xs ge
  have ord : (xs.mergeSort ge).Pairwise (· ≥ ·) := by
    have z := List.sorted_mergeSort (le := ge)
      (by simp [ge]; omega) (by simp [ge]; omega) xs
    simpa [ge] using z
  obtain ⟨l,r,e,u,v⟩ := fill _ ord (2^b) (2^b) (by
    rw [perm_mass p]; rw [Nat.pow_succ] at h; omega) (by
      intro i hi
      have d := Nat.pow_dvd_pow 2 (small i (by simpa using hi))
      exact ⟨d,d⟩)
  exact ⟨l,r,p.symm.trans e,u,v⟩

#print axioms perm_mass
#print axioms append_mass
#print axioms grouped
#print axioms divide
end MoralAttention.Weighted
