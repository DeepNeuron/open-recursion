import Std

/- PRE-8275. Codex GPT-6 at Deep Prasad's request, 2026-12-28.
   Limitation origin unknown. Integer certificates for the registered model. -/
namespace Hope

-- For cap n, use 2^n equal conditional worlds, exactly one all-miss world.
def mass (n : Nat) : Nat := 2^n
def found (n : Nat) : Nat := mass n - 1
def funded (B n : Nat) : Prop := n = 0 ∨ n+4 ≤ B

theorem mass_pos (n : Nat) : 0 < mass n := Nat.pow_pos (by decide)

-- Total probes used over all real-world streams. Every stream pays for
-- its first probe, and just the first-miss half proceeds to the subtree.
def used : Nat → Nat
  | 0 => 0
  | n+1 => mass (n+1) + used n

theorem real_cost (n : Nat) : used n = 2 * found n := by
  induction n with
  | zero => decide
  | succ n ih =>
    have pos := mass_pos n
    have twice : mass (n+1) = mass n * 2 := by simp [mass, Nat.pow_succ]
    rw [used, ih]
    unfold found
    omega

-- Net numerator under 1 real block and 4 absent blocks of equal size.
theorem net_identity (n : Nat) :
    24 * (found n : Int) - 4 * found n - used n - 4 * (n * mass n : Nat) =
    18 * (found n : Int) - 4 * (n * mass n : Nat) := by
  rw [real_cost]
  omega

theorem no_finite_guarantee (n : Nat) : found n < mass n := by
  have := mass_pos n
  unfold found
  omega

theorem live (B : Nat) : (∃ n, funded B n ∧ 0 < found n) ↔ 5 ≤ B := by
  constructor
  · rintro ⟨n, h, pos⟩
    have : n ≠ 0 := by intro e; subst n; revert pos; decide
    unfold funded at h
    omega
  · intro h
    exact ⟨1, Or.inr h, by decide⟩

theorem coverage (n : Nat) : 19 * mass n ≤ 20 * found n ↔ 5 ≤ n := by
  have pos := mass_pos n
  unfold found
  by_cases h : 5 ≤ n
  · have m : 32 ≤ mass n := Nat.pow_le_pow_right (by decide : 0 < 2) h
    omega
  · have m : mass n ≤ 16 := Nat.pow_le_pow_right (by decide : 0 < 2) (show n ≤ 4 by omega)
    omega

theorem reserve (B : Nat) :
    (∃ n, funded B n ∧ 19 * mass n ≤ 20 * found n) ↔ 9 ≤ B := by
  simp only [coverage, funded]
  constructor
  · rintro ⟨n, h, hn⟩; omega
  · intro h; exact ⟨5, Or.inr h, by decide⟩

-- Posterior after n misses = 1/(1+4*2^n). Test if 10 times it exceeds 1.
theorem continue_iff (n : Nat) : 1 + 4*mass n < 10 ↔ n < 2 := by
  by_cases h : 2 ≤ n
  · have m : 4 ≤ mass n := Nat.pow_le_pow_right (by decide : 0 < 2) h
    omega
  · have m : mass n ≤ 2 := Nat.pow_le_pow_right (by decide : 0 < 2) (show n ≤ 1 by omega)
    omega

-- V = (18*found - 4*n*mass)/(5*mass). Only cap two achieves V = 11/10.
theorem best (n : Nat) :
    36 * found n ≤ 11 * mass n + 8 * (n * mass n) ∧
    (36 * found n = 11 * mass n + 8 * (n * mass n) ↔ n = 2) := by
  by_cases h : 4 ≤ n
  · have mul := Nat.mul_le_mul_right (mass n) h
    have := no_finite_guarantee n
    omega
  · have : n = 0 ∨ n = 1 ∨ n = 2 ∨ n = 3 := by omega
    rcases this with rfl | rfl | rfl | rfl <;> decide

-- A supporting line at caps four and five. Conditional found count F,
-- total mass M and weighted cap count C satisfy 32 F ≤ 26 M + C.
theorem support (n : Nat) :
    32 * found n ≤ 26 * mass n + n * mass n := by
  by_cases h : 6 ≤ n
  · have mul := Nat.mul_le_mul_right (mass n) h
    have := no_finite_guarantee n
    omega
  · have : n = 0 ∨ n = 1 ∨ n = 2 ∨ n = 3 ∨ n = 4 ∨ n = 5 := by omega
    rcases this with rfl | rfl | rfl | rfl | rfl | rfl <;> decide

-- Repetition supplies arbitrary rational weights after clearing denominators.
def M (ns : List Nat) := (ns.map mass).sum
def F (ns : List Nat) := (ns.map found).sum
def C (ns : List Nat) := (ns.map (fun n => n * mass n)).sum

theorem mixed (ns : List Nat) : 32 * F ns ≤ 26 * M ns + C ns := by
  induction ns with
  | nil => decide
  | cons n ns ih =>
    have h := support n
    simp only [F, M, C, List.map_cons, List.sum_cons] at *
    omega

theorem tradeoff (ns : List Nat) :
    (19 * M ns ≤ 20 * F ns → 36 * F ns + M ns ≤ 8 * C ns) ∧
    (4 * C ns ≤ 18 * F ns → 55 * F ns ≤ 52 * M ns) := by
  have := mixed ns
  omega

-- Three mass-16 blocks and one mass-32 block put 2/5 of weight on cap 5.
theorem target_attained :
    let xs := [4,4,4,5]
    0 < M xs ∧ 20 * F xs = 19 * M xs ∧ 36 * F xs + M xs = 8 * C xs := by
  decide

-- 41 mass-16 blocks, 7 mass-32 blocks, so weight on cap 5 is 14/55.
theorem breakeven_attained :
    let xs := List.replicate 41 4 ++ List.replicate 7 5
    0 < M xs ∧ 55 * F xs = 52 * M xs ∧ 4 * C xs = 18 * F xs := by
  decide

#print axioms real_cost
#print axioms net_identity
#print axioms no_finite_guarantee
#print axioms live
#print axioms reserve
#print axioms continue_iff
#print axioms best
#print axioms mixed
#print axioms tradeoff
#print axioms target_attained
#print axioms breakeven_attained
end Hope
