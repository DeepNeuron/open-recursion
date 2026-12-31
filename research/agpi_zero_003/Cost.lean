import Std
namespace Cost

-- If the first check rejects, that block has to be read twice. If it
-- passes, pay for that check and face the remaining worst case.
def worst : List Nat → Nat
  | [] => 0
  | b :: bs => b + 1 + max (b + bs.sum) (worst bs)

def extra : List Nat → Nat
  | [] => 0
  | b :: bs => 1 + max b (extra bs)

theorem accounting (bs : List Nat) : worst bs = bs.sum + extra bs := by
  induction bs with
  | nil => rfl
  | cons b bs ih =>
    simp only [worst, extra, List.sum_cons, ih]
    omega

def capacity : Nat → Nat → Nat
  | 0, _ => 0
  | _+1, 0 => 0
  | r+1, m+1 => r + capacity r m

-- Cap the number of blocks as well as the total overhead.
theorem slots (r m : Nat) (bs : List Nat) (e : extra bs ≤ r)
    (l : bs.length ≤ m) : bs.sum ≤ capacity r m := by
  induction bs generalizing r m with
  | nil => simp
  | cons b bs ih =>
    cases r with
    | zero => simp [extra] at e
    | succ r =>
      cases m with
      | zero => simp at l
      | succ m =>
        simp only [extra] at e
        simp only [List.length_cons] at l
        have := ih r m (by omega) (by omega)
        rw [List.sum_cons, capacity]
        omega

theorem block_bound (bs : List Nat) : bs.length ≤ extra bs := by
  induction bs with
  | nil => simp
  | cons _ _ ih =>
    simp only [extra, List.length_cons]
    omega

theorem optimum (bs : List Nat) (total : bs.sum = 32) :
    41 ≤ worst bs ∧ (worst bs ≤ 41 → 38 ≤ bs.sum + bs.length) := by
  have shape := block_bound bs
  rw [accounting]
  constructor
  · by_cases h : extra bs ≤ 8
    · have upper : bs.sum ≤ 28 := slots 8 8 bs h (by omega)
      omega
    · omega
  · intro bound
    by_cases h : bs.length ≤ 5
    · have upper : bs.sum ≤ 30 := slots 9 5 bs (by omega) h
      omega
    · omega

def schedule := [8, 7, 6, 5, 4, 2]
theorem attained : schedule.sum = 32 ∧ worst schedule = 41 ∧
    schedule.sum + schedule.length = 38 := by decide

#print axioms optimum
#print axioms attained
end Cost
