import Std

namespace Price
set_option maxRecDepth 8192
set_option maxHeartbeats 3000000

-- The all-zero transcript accumulates one factor per distinct
-- refresh draw that was read, even if some of its reads came later.
def covers (s p : Nat) : Prop := 20 * 98^s * 97^p ≤ 100^(s+p)

theorem calls (s p : Nat) (h : covers s p) : 99 ≤ s+p := by
  have small : ∀ n ∈ List.range 99, 100^n < 20*97^n := by decide +kernel
  apply Classical.byContradiction
  intro ne
  have bad := small (s+p) (List.mem_range.mpr (by omega))
  rw [Nat.pow_add 97, ← Nat.mul_assoc] at bad
  exact Nat.not_lt.mpr (Nat.le_trans
    (Nat.mul_le_mul_right _ (Nat.mul_le_mul_left 20 (Nat.pow_le_pow_left (by decide) s))) h) bad

-- At fixed total reads and calls, splitting a pair into two singles
-- improves survival for the detector. This general bound also handles
-- paths with additional calls. Check the largest p at each s.
theorem enoughPairs {s p q : Nat} (h : covers s p) (hp : p ≤ q) : covers s q := by
  obtain ⟨d,rfl⟩ := Nat.exists_eq_add_of_le hp
  unfold covers at *
  rw [Nat.pow_add 97, ← Nat.mul_assoc, ← Nat.add_assoc, Nat.pow_add 100]
  exact Nat.mul_le_mul h (Nat.pow_le_pow_left (by decide) d)

theorem spend (s p : Nat) (h : covers s p) : 790 ≤ 6*s + 8*p := by
  have small : ∀ i ∈ List.range 132, ¬ covers i ((394-3*i)/4) := by
    unfold covers
    decide +kernel
  apply Classical.byContradiction
  intro ne
  exact small s (List.mem_range.mpr (by omega)) (enoughPairs h (by omega))

-- With no more than 99 draws, the 197th bit purchase is mandatory.
theorem slots (s p : Nat) (h : covers s p) (limit : s+p ≤ 99) :
    197 ≤ s+2*p := by
  have := spend s p h
  omega

-- U counts executions beyond the required 99 in each of five programs.
-- K is the total number of purchased bits. The program with the fewest
-- extra calls is charged every bit in this relaxation.
theorem global {u e k : Nat} (cheapest : 5*e ≤ u)
    (one : 790 ≤ 4*(99+e) + 2*k) (budget : 2871 + 4*u + 2*k ≤ 3270) :
    (u = 0 ∧ 197 ≤ k ∧ k ≤ 199) ∨ (u = 1 ∧ k = 197) := by omega

-- Losing two rare alternatives under 98 earlier complete observations
-- or losing one when only 195 earlier bits are available breaks 95%.
theorem required :
    100^99 < 20*97^98*99 ∧
    100^99 < 20*97^97*98*98 ∧
    100^99 < 20*97^98*100 ∧
    20*97^98*98 ≤ 100^99 := by decide +kernel

-- If m final commands remain after read 197, at most 5+7m units
-- can be available, including one unspent unit.
theorem tailBudget {m used left : Nat}
    (spent : 2871 + 2*197 ≤ used + 7*m) (cap : used + left ≤ 3270) :
    left ≤ 5 + 7*m := by omega

-- Early commands must each succeed on one of two specified rare words.
-- At most m can need a retest per word, plus at most one direct credit.
theorem earlyCount {early late onW onV direct : Nat}
    (needed : 4 ≤ early) (assign : early ≤ onW + onV + direct)
    (w : onW ≤ late) (v : onV ≤ late) (solo : direct ≤ 1) :
    2 ≤ late := by omega

#print axioms calls
#print axioms spend
#print axioms slots
#print axioms global
#print axioms required
#print axioms tailBudget
#print axioms earlyCount
end Price
