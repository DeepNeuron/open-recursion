import Std
namespace Boundary
set_option maxRecDepth 30000
set_option maxHeartbeats 12000000

-- In order, a,b,c are continuation risks after spending 3,4,7 ticks.
-- One tick costs two units. Values are weighted per 1000 shots.
def branch (m a b c : Nat) :=
  min ((m+10)*a) (min (m*b) ((m-1)*c) + min (10*b) (9*c))
def step (a b c : Nat) := branch 970 a b c + branch 10 a b c

-- For either value of the first read, the available branches are
-- discard now, or buy the second read and decide separately on its
-- two results. The continuation costs a' and b' may reflect a more
-- expensive order than the two cheapest reads first.
inductive Choice (m a b c : Nat) : Nat → Prop where
  | discard : Choice m a b c ((m+10)*a)
  | continueWith (x y : Nat)
      (hx : x = m*b ∨ x = (m-1)*c)
      (hy : y = 10*b ∨ y = 9*c) : Choice m a b c (x+y)

theorem optimalBranch (m a b c : Nat) :
    Choice m a b c (branch m a b c) ∧
    ∀ a' b' z, a ≤ a' → b ≤ b' → Choice m a' b' c z → branch m a b c ≤ z := by
  constructor
  · unfold branch
    rcases Nat.le_total ((m+10)*a) (min (m*b) ((m-1)*c) + min (10*b) (9*c)) with h|h
    · rw [Nat.min_eq_left h]
      exact Choice.discard
    · rw [Nat.min_eq_right h]
      apply Choice.continueWith
      · rcases Nat.le_total (m*b) ((m-1)*c) with l|l
        · exact .inl (Nat.min_eq_left l)
        · exact .inr (Nat.min_eq_right l)
      · omega
  · intro a' b' z ha hb action
    unfold branch
    cases action with
    | discard => exact Nat.le_trans (Nat.min_le_left _ _) (Nat.mul_le_mul_left _ ha)
    | continueWith x y hx hy =>
      apply Nat.le_trans (Nat.min_le_right _ _)
      apply Nat.add_le_add
      · rcases hx with e|e
        · rw [e]
          exact Nat.le_trans (Nat.min_le_left _ _) (Nat.mul_le_mul_left _ hb)
        · rw [e]
          exact Nat.min_le_right _ _
      · omega

theorem monotone {a b c x y z : Nat} (ha : a ≤ x) (hb : b ≤ y) (hc : c ≤ z) :
    step a b c ≤ step x y z := by
  have mm {p q r s : Nat} (hp : p ≤ r) (hq : q ≤ s) : min p q ≤ min r s := by omega
  have mono (m : Nat) : branch m a b c ≤ branch m x y z :=
    mm (Nat.mul_le_mul_left _ ha)
      (Nat.add_le_add (mm (Nat.mul_le_mul_left _ hb) (Nat.mul_le_mul_left _ hc))
        (mm (Nat.mul_le_mul_left _ hb) (Nat.mul_le_mul_left _ hc)))
  exact Nat.add_le_add (mono 970) (mono 10)

-- Clearing an arbitrary common denominator d preserves the recurrence.
theorem homogeneous (a b c d : Nat) :
    d * step a b c = step (d*a) (d*b) (d*c) := by
  have dist (x y : Nat) : d * min x y = min (d*x) (d*y) := by
    rcases Nat.le_total x y with e|e
    · rw [Nat.min_eq_left e, Nat.min_eq_left (Nat.mul_le_mul_left d e)]
    · rw [Nat.min_eq_right e, Nat.min_eq_right (Nat.mul_le_mul_left d e)]
  simp only [step, branch, Nat.mul_add, dist]
  simp only [← Nat.mul_assoc, Nat.mul_comm d 970, Nat.mul_comm d 10,
    Nat.mul_comm d 9, Nat.mul_comm d (970-1), Nat.mul_comm d (10-1),
    Nat.mul_comm d (970+10), Nat.mul_comm d (10+10)] <;> rfl

def scale := 1000000000000
def base := 10000000000000

-- Shift register with newest value in the low digit. Seed budgets 0..6
-- at scale. Digit 2 is b-3, digit 3 is b-4 and digit 6 is b-7.
def seed := scale * ((base^7 - 1) / (base-1))
def next (round reg : Nat) :=
  let a := (reg / base^2) % base
  let b := (reg / base^3) % base
  let c := (reg / base^6) % base
  let n := (step a b c + round) / 1000
  (reg % base^6) * base + n

def run (round : Nat) : Nat → Nat
  | 0 => seed
  | i+1 => next round (run round i)

-- 6 + 4066 = 4072. Compare the previous lower and current upper bounds.
theorem boundary :
    run 0 4066 / base % base = 50019580935 ∧
    run 999 4066 % base = 49982772434 ∧
    20 * 50019580935 > scale ∧ 20 * 49982772434 ≤ scale := by decide +kernel

theorem fixed :
    20*996^747 > 1000^747 ∧ 20*996^748 ≤ 1000^748 ∧
    20*999^2994 > 1000^2994 ∧ 20*999^2995 ≤ 1000^2995 := by decide +kernel

#print axioms optimalBranch
#print axioms monotone
#print axioms homogeneous
#print axioms boundary
#print axioms fixed
end Boundary
