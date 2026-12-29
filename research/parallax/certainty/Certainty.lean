import Std

/- PARALLAX III, fixed-cohort mass accounting and binary decision boundaries.
   Codex GPT-6, 2026-12-28, requested by Deep Prasad. Limitation origin unknown. -/
namespace Certainty

-- A correct prediction stays correct. One in four remaining errors is fixed.
-- Multiply the cohort size by four to keep all weights integral.
def mass : Nat → Nat × Nat
  | 0 => (4, 1)
  | n+1 => let (a,b) := mass n; (4*a+b, 3*b)

theorem invariant (n : Nat) :
    0 < (mass n).2 ∧ 4 * (mass n).2 ≤ (mass n).1 ∧
    (mass n).1 + (mass n).2 = 5 * 4^n := by
  induction n with
  | zero => decide
  | succ n ih =>
    simp only [mass, Nat.pow_succ]
    omega

-- Accuracy has denominator 5*4^n. Conditional on reaching step n,
-- timely correctness for the next probe has an extra survival factor 9/10.
theorem every_step (n : Nat) :
    4 * (mass n).1 < (mass (n+1)).1 ∧
    9 * (mass (n+1)).1 < 40 * (mass n).1 := by
  have h := invariant n
  simp only [mass]
  omega

theorem timely (n : Nat) :
    9^(n+1) * (mass (n+1)).1 < 40 * (9^n * (mass n).1) := by
  have h := Nat.mul_lt_mul_of_pos_left (every_step n).2 (by exact Nat.pow_pos (by decide : 0 < 9) : 0 < 9^n)
  rw [Nat.pow_succ, Nat.mul_assoc]
  exact lt_of_lt_of_eq h (by ac_rfl)

-- h/d is expiry probability. G is the expected continuation value conditional
-- on survival, including optimal later decisions. C is paid on entry.
theorem buy_iff (d h G C S : Int) :
    d * S < (d-h)*G - d*C ↔ d*(G-S) > d*C + h*G := by
  rw [Int.sub_mul, Int.mul_sub]
  omega

-- Prior p/n on the more likely direction. Signal likelihoods are 3/4 and
-- 1/4. Branch masses give 4n times conditional-stop value times probability.
def stop (a b : Int) := max 0 (max (a - 4*b) (b - 4*a))
def branches (p n : Int) := stop (3*p) (n-p) + stop p (3*(n-p))
def now (p n : Int) := 20 * stop p (n-p)
def buy (p n : Int) := 4 * branches p n - n

theorem pieces (n p : Int) (hn : 0 < n) (lo : n ≤ 2*p) (hi : p ≤ n) :
    (stop p (n-p) = 0 ∧ 5*p ≤ 4*n ∨ stop p (n-p) = 5*p-4*n ∧ 4*n ≤ 5*p) ∧
    (branches p n = 0 ∧ 7*p ≤ 4*n ∨
     branches p n = 7*p-4*n ∧ 4*n ≤ 7*p ∧ 13*p ≤ 12*n ∨
     branches p n = 20*p-16*n ∧ 12*n ≤ 13*p) := by
  have e : stop p (n-p) = max 0 (5*p-4*n) := by unfold stop; omega
  have f : stop (3*p) (n-p) = max 0 (7*p-4*n) := by unfold stop; omega
  have g : stop p (3*(n-p)) = max 0 (13*p-12*n) := by unfold stop; omega
  unfold branches
  rw [e, f, g]
  constructor
  · omega
  · by_cases a : 7*p ≤ 4*n
    · left; omega
    · right
      by_cases b : 13*p ≤ 12*n
      · left; omega
      · right; omega

theorem band (n p : Int) (hn : 0 < n) (lo : n ≤ 2*p) (hi : p ≤ n) :
    (buy p n > now p n ↔ 17*n < 28*p ∧ 8*p < 7*n) ∧
    (buy p n = now p n ↔ 17*n = 28*p ∨ 8*p = 7*n) ∧
    (0 < now p n ↔ 4*n < 5*p) := by
  unfold buy now
  obtain ⟨A,B⟩ := pieces n p hn lo hi
  rcases A with a | a <;> rcases B with b | b | b <;> omega

-- At hazard 7/8 scale by 160n. Larger hazards only decrease the buy value.
theorem collapse (n p : Int) (hn : 0 < n) (lo : n ≤ 2*p) (hi : p ≤ n) :
    5 * branches p n - 8*n ≤ 160 * stop p (n-p) ∧
    (5 * branches p n - 8*n = 160 * stop p (n-p) ↔ 5*p = 4*n) := by
  obtain ⟨A,B⟩ := pieces n p hn lo hi
  rcases A with a | a <;> rcases B with b | b | b <;> omega

-- Scale values at depth k by (a+b)*20^k, with a,b joint masses.
def value : Nat → Int → Int → Int
  | 0, a, b => stop a b
  | k+1, a, b => max (20^(k+1) * stop a b)
      (4 * (value k (3*a) b + value k a (3*b)) - 20^k*(a+b))

theorem option_value :
    buy 1 2 = -2 ∧ value 1 1 1 = 0 ∧ value 2 1 1 = 88 := by decide

#print axioms invariant
#print axioms every_step
#print axioms timely
#print axioms buy_iff
#print axioms band
#print axioms collapse
#print axioms option_value
end Certainty

namespace Certainty
-- First probe: 17/20 accurate. Compare expiry h/d to the probability
-- of acting incorrectly while the opportunity is still available.
theorem crossings (h d : Int) :
    (17*(d-h) = 16*d ↔ 17*h = d) ∧
    (20*h = 3*(d-h) ↔ 23*h = 3*d) ∧
    (d < 17*h ∧ 23*h < 3*d →
      17*(d-h) < 16*d ∧ 20*h < 3*(d-h)) := by omega
#print axioms crossings
end Certainty
