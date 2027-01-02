import Init

namespace Unknown.Order

/-- Two pairs drawn independently from the same symmetric row
    (a,b,b,d). Return (loss, hold, win) in units of squared row mass. -/
def kernel (a b d : Nat) : Nat × Nat × Nat :=
  let loss := 4*(b*b)
  let win := 2*(a*d)
  (loss, (a+b+b+d)^2 - loss - win, win)

theorem rows :
    kernel 9 3 1 = (36,202,18) ∧ kernel 1 3 9 = (36,202,18) ∧
    kernel 4 4 4 = (64,160,32) ∧ kernel 5 3 5 = (36,170,50) := by decide

/-- Under four iid bits of any fixed bias, each of the six two-one
    strings has identical mass, even if the bias changes next block. -/
theorem fair (loss hold win : Nat) (h : loss = 2*win) :
    loss + 2*hold + 4*win = 2*(loss + hold + win) := by omega

/-- Gap d means a further factor 2^d is required. At gap 0 we already
    crossed and all 256 continuations count, regardless of future losses. -/
def best : Nat → Nat → Nat
  | 0, 0 => 1
  | 0, _+1 => 0
  | n+1, 0 => 256^(n+1)
  | n+1, d+1 =>
    let l := best n (d+2)
    let s := best n (d+1)
    let w := best n d
    max (36*l + 202*s + 18*w) (64*l + 160*s + 32*w)

/-- A single step of the stopped wealth bound in integer arithmetic. -/
theorem step (d l s w mass : Nat)
    (hl : 2^(d+2)*l ≤ mass) (hs : 2^(d+1)*s ≤ mass) (hw : 2^d*w ≤ mass) :
    2^(d+1) * max (36*l + 202*s + 18*w) (64*l + 160*s + 32*w) ≤ mass*256 := by
  rw [Nat.pow_succ, Nat.pow_succ, Nat.mul_assoc, Nat.mul_assoc] at hl
  rw [Nat.pow_succ, Nat.mul_assoc, Nat.mul_left_comm (2^d) 2 s] at hs
  rw [Nat.mul_left_comm (2^d) 2 (2*l), Nat.mul_left_comm (2^d) 2 l] at hl
  rcases Nat.le_total (36*l + 202*s + 18*w) (64*l + 160*s + 32*w) with h | h
  · rw [Nat.max_eq_right h, Nat.pow_succ, Nat.mul_assoc, Nat.mul_left_comm (2^d) 2,
        Nat.mul_add (2^d), Nat.mul_add (2^d), Nat.mul_left_comm (2^d) 64,
        Nat.mul_left_comm (2^d) 160, Nat.mul_left_comm (2^d) 32]
    omega
  · rw [Nat.max_eq_left h, Nat.pow_succ, Nat.mul_assoc, Nat.mul_left_comm (2^d) 2,
        Nat.mul_add (2^d), Nat.mul_add (2^d), Nat.mul_left_comm (2^d) 36,
        Nat.mul_left_comm (2^d) 202, Nat.mul_left_comm (2^d) 18]
    omega

theorem anytime (n d : Nat) : 2^d * best n d ≤ 256^n := by
  induction n generalizing d with
  | zero => cases d <;> simp [best]
  | succ n ih =>
    cases d with
    | zero => simp [best]
    | succ d =>
      rw [best, Nat.pow_succ 256]
      exact step d _ _ _ _ (ih (d+2)) (ih (d+1)) (ih d)

theorem sixteenth (n : Nat) : 16 * best n 4 ≤ 256^n := anytime n 4

/-- Even a valid order test need not grow in log wealth on every
    nontrivial mixture. Here the middle and low laws have equal weight. -/
theorem weak_mixture :
    13*5 > 7*7 ∧ 2*(13*5) < 4*(7*7) ∧ kernel 13 7 5 = (196,698,130) := by
  decide

/-- For totals 0..4 the statistic 4 P(0 or 4) + 25 P(1 or 3)
    equals 13 throughout the old hull and differs under the target. -/
theorem counts_also_separate :
    4*(81+1) + 25*(108+12) = 13*256 ∧
    4*(16+16) + 25*(64+64) = 13*256 ∧
    4*(25+25) + 25*(60+60) < 13*256 := by decide

#print axioms rows
#print axioms fair
#print axioms step
#print axioms anytime
#print axioms sixteenth
#print axioms weak_mixture
#print axioms counts_also_separate
end Unknown.Order
