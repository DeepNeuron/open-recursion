import Std

namespace LongRun

-- A stream of binary actions, with the first n actions read at time n.
def ones (x : Nat → Bool) : Nat → Nat
  | 0 => 0
  | n+1 => ones x n + (if x n then 1 else 0)

def change (x : Nat → Bool) (i : Nat) : Nat → Bool :=
  fun j => if j = i then !x j else x j

theorem unchanged (x : Nat → Bool) (i n : Nat) (h : n ≤ i) :
    ones (change x i) n = ones x n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [ones, ones, ih (by omega)]
    simp [change, show n ≠ i by omega]

-- A flip changes the numerator by exactly one at every later finite time.
-- Both readouts use the identical strictly positive denominator (n+1)^2.
theorem persists (x : Nat → Bool) (i n : Nat) (h : i < n) :
    if x i then ones (change x i) n + 1 = ones x n
    else ones (change x i) n = ones x n + 1 := by
  induction n with
  | zero => omega
  | succ n ih =>
    rw [ones, ones]
    by_cases e : n = i
    · subst n
      rw [unchanged x i i (by omega)]
      cases he : x i <;> simp [change, he]
    · have hi := ih (by omega)
      have he : change x i n = x n := by simp [change, e]
      rw [he]
      split at hi <;> simp_all <;> omega

theorem bounded (x : Nat → Bool) (n : Nat) : ones x n ≤ n := by
  induction n with
  | zero => exact Nat.le_refl 0
  | succ n ih => rw [ones]; split <;> omega

-- Exact rational convergence: for each positive k, all n >= k have
-- ones(x,n)/(n+1)^2 < 1/k. No floating-point or asymptotic approximation.
theorem uniform_limit (k : Nat) :
    ∀ n ≥ k, ∀ x : Nat → Bool, k * ones x n < (n+1)^2 := by
  intro n h x
  rw [Nat.pow_two]
  exact Nat.lt_of_le_of_lt (Nat.mul_le_mul h (bounded x n))
    (by simp only [Nat.mul_succ, Nat.succ_mul]; omega)

-- The same choices with non-decaying cumulative count stay separated.
-- With denominator n the two constant streams realize 0 and 1 for n > 0.
theorem contrast (n : Nat) :
    ones (fun _ => false) n = 0 ∧ ones (fun _ => true) n = n := by
  induction n with
  | zero => exact ⟨rfl, rfl⟩
  | succ n ih => simp [ones, ih.1, ih.2]

-- Additional boundary check. Persistent disagreement on a stabilizing
-- discrete readout cannot disappear into a common limiting value.
def Stable (x : Nat → Bool) (b : Bool) : Prop := ∃ k, ∀ n ≥ k, x n = b

theorem stable_separation (x y : Nat → Bool) (a b : Bool) (i : Nat)
    (hx : Stable x a) (hy : Stable y b) (different : ∀ n > i, x n ≠ y n) :
    a ≠ b := by
  obtain ⟨k, hk⟩ := hx
  obtain ⟨l, hl⟩ := hy
  let n := i + k + l + 1
  have h := different n (by unfold n; omega)
  rwa [hk n (by unfold n; omega), hl n (by unfold n; omega)] at h

#print axioms stable_separation
#print axioms persists
#print axioms uniform_limit
#print axioms contrast
end LongRun
