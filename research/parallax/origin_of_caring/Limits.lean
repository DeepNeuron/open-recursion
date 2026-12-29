import Std

namespace Limits

/-- Three observed inputs are compatible with an unseen fourth bit.
No observer of these inputs can guarantee the correct channel in both assignments. -/
def flexible (input : Fin 4) := input == 3
def locked (_input : Fin 4) := false
def sample (g : Fin 4 → Bool) := (g 0, g 1, g 2)

theorem hidden_fourth :
    sample flexible = sample locked ∧ flexible 3 ≠ locked 3 := by decide

theorem no_perfect_choice (decideLeft : (Bool × Bool × Bool) → (Bool × Bool × Bool) → Bool) :
    ¬ (decideLeft (sample flexible) (sample locked) = true ∧
       decideLeft (sample locked) (sample flexible) = false) := by
  rw [hidden_fourth.1]
  simp

/-- Uniform default, with one opportunity to pay. Suppose a positive
assignment is retained in s of n equiprobable scenarios. A payment
then gains capacity in s and loses it in n-s versus staying free.
The tradeoff parameter is an external valuation in common units. -/
def gain (s n value cost : Int) := s * value - (n-s)*value - n*cost

theorem boundary (s n value cost : Int) :
    gain s n value cost > 0 ↔ (2*s - n)*value > n*cost := by
  unfold gain
  rw [Int.sub_mul, Int.sub_mul, Int.mul_assoc]
  omega

theorem parity (s n : Int) (h : n = 2*s) : gain s n 1 0 = 0 := by
  unfold gain
  simp
  omega

theorem stability (s n : Int) :
    gain s n 1 0 > 0 ↔ 2*s > n := by
  rw [boundary]
  simp
  omega

/-- At a fixed depth a rule has v active flexible tables and k active
constant tables. Each pair is repeated over the same 24 orderings. -/
def saves (v k : Nat) := v * (2-k) * 24
def closes (v k : Nat) := (14-v) * k * 24

theorem complementary (v k : Nat) (hv : v ≤ 14) (hk : k ≤ 2) :
    saves v k = closes (14-v) (2-k) ∧ closes v k = saves (14-v) (2-k) := by
  simp [saves, closes, Nat.sub_sub_self hv, Nat.sub_sub_self hk]

/-- For a fixed order, a binary word is nonconstant once it has
a change. Of 16 possible complete words remove the two families
extending an all-equal d-prefix. These are *paid* directions per pair. -/
def ceilingFor (d : Nat) := (16 - 2 * 2^(4-d)) * 2 * 24

theorem ceilings :
    [1,2,3,4].map ceilingFor = [0,384,576,672] := by decide

/-- No always-correct signed purchase can be obtained by calling
the all-zero trace active only when it comes from a flexible channel.
This assumes both processes use the identical signal rule. -/
theorem ambiguous (a b : Bool) :
    ¬ ((a = true ∧ b = false) ∧ (b = true ∧ a = false)) := by
  cases a <;> cases b <;> decide

/-- At depths 2, 3 and 4 let e be the number of flexible completions
of each constant prefix (3,1,0). There are 14-2e mixed-prefix tables.
At most m of those activate. The k active constant prefixes also
activate k*e flexible tables. The latch reaches this upper bound. -/
theorem upper (e m k : Nat) (he : e ≤ 3) (hm : m ≤ 14-2*e) (hk : k ≤ 2) :
    saves (m+k*e) k ≤ saves (14-2*e) 0 := by
  unfold saves
  have casesK : k = 0 ∨ k = 1 ∨ k = 2 := by omega
  rcases casesK with h | h | h <;> subst k <;> simp <;> omega

/-- An immutable binding is not itself a direction of value. Even
if capacity is preserved, its positive evaluation is an assumption. -/
theorem opposite_criteria (p q : Int) (h : p > q) : -p < -q := by omega

#print axioms hidden_fourth
#print axioms no_perfect_choice
#print axioms boundary
#print axioms parity
#print axioms stability
#print axioms complementary
#print axioms upper
#print axioms ceilings
#print axioms ambiguous
#print axioms opposite_criteria
end Limits
