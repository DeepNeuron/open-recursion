
namespace ProofReading

inductive Verdict where | supports | refutes | inconclusive deriving DecidableEq

def decidePanel (control qualified : Nat) : Verdict :=
  if control == 0 then .inconclusive else
  if qualified == 0 then .refutes else .supports

theorem eligible (control qualified : Nat) :
    decidePanel control qualified = .refutes ↔ control ≠ 0 ∧ qualified = 0 := by
  unfold decidePanel
  split <;> simp_all

-- In a valid opposite pair there is exactly one correct reply unless
-- the reader switches. Correct switches add one and reversed switches lose one.
theorem pairBalance (a b key : Nat) (ha : a ≤ 1) (hb : b ≤ 1) (hk : key ≤ 1) :
    (a == key).toNat + (b == 1-key).toNat + (a != b).toNat =
      1 + 2 * (exactPair a b key).toNat := by
  have ab : a = 0 ∨ a = 1 := by omega
  have bb : b = 0 ∨ b = 1 := by omega
  have kb : key = 0 ∨ key = 1 := by omega
  rcases ab with rfl | rfl <;> rcases bb with rfl | rfl <;>
    rcases kb with rfl | rfl <;> decide

-- Necessary conditions on released margins. Invalid answers can cost
-- at most one hit per missing reply relative to the valid-pair identity.
def margins (n valid yes correct flips both perfect : Nat) : Bool :=
  let pairs := 6*n
  valid ≤ 2*pairs && correct ≤ valid && flips ≤ yes && yes+flips ≤ valid &&
  both ≤ flips && perfect ≤ 6 && perfect*n ≤ both && both ≤ 6*(n-1)+perfect &&
  2*both ≤ correct && 2*(flips-both)+correct ≤ valid &&
  correct+flips ≤ pairs+2*both && valid+2*both ≤ pairs+correct+flips

def joint (parts : List Nat) (count : Nat) : Bool :=
  parts.all (count ≤ ·) && parts.sum ≤ 6*(parts.length-1)+count

end ProofReading
