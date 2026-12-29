import Pool

namespace RescuePool
open Bridge

-- Keep the approved prefix through t. Thereafter the installed base
-- stays fixed. The horizon and existing contribution end dates do not move.
def held (x : Plan) (t u : Nat) := units x t + (u-t)*x t
def served (n : Nat) (x : Plan) (t H : Nat) := service n x t + (H-t)*(n-x t)
def prize (n e q : Nat) := if q = n then e+1 else 0
def payment (n r k e a q : Nat) := r*a + k*q + prize n e q

variable {x : Plan} {n H c r b k e w : Nat}

-- While an incomplete project has stopped, no new setup invoices
-- arrive. All replacement payments remain affordable when due.
theorem stop_liquid (cash : Cash H r b k w x) (done : Closed n H r b k e x)
    {t : Nat} (ht : t ≤ H) (u : Nat) :
    r * held x t u + k*x t ≤ w + b * held x t u := by
  have first := cash t ht
  have more := Nat.mul_le_mul_right ((u-t)*x t) (Nat.le_of_lt (positive done))
  unfold held
  rw [Nat.mul_add, Nat.mul_add b]
  omega

-- Repay seed from finite receipts, including the prize on completed
-- deployments only. Neither a new member nor a second cohort contributes.
theorem settle (ok : Legal n H c x) (done : Closed n H r b k e x)
    {t : Nat} (ht : t ≤ H) :
    payment n r k e (held x t H) (x t) ≤ b * held x t H := by
  have net : k*x t + prize n e (x t) ≤ (b-r) * held x t H := by
    by_cases fin : x t = n
    · have bound := tail_bound ok t ht
      rw [← fin] at bound
      have rich := Nat.lt_of_lt_of_le (close_net.mp done).2
        (Nat.mul_le_mul_left (b-r) bound)
      unfold held prize
      rw [if_pos fin]
      rw [← fin] at rich
      omega
    · rw [prize, if_neg fin, Nat.add_zero]
      exact stop_repaid ok done t ht
  have base := Nat.mul_le_mul_right (held x t H) (Nat.le_of_lt (positive done))
  rw [Nat.sub_mul] at net
  unfold payment
  omega

-- Provider net income plus its actual setup costs. Incomplete stops
-- get exactly the baseline after costs, without a termination penalty.
theorem income (ok : Legal n H c x) {t : Nat} (ht : t ≤ H) (r k e : Nat) :
    r * served n x t H + payment n r k e (held x t H) (x t) =
      r * (n*H) + prize n e (x t) + k*x t := by
  have total : served n x t H + held x t H = n*H := by
    have h := baseline ok t ht
    have := Nat.mul_le_mul_left n ht
    have m := Nat.mul_le_mul_left (H-t) (ok.2.1 t ht)
    unfold served held
    rw [Nat.mul_sub, Nat.mul_comm (H-t) n, Nat.mul_sub]
    rw [Nat.mul_comm (H-t) n, Nat.mul_sub] at m
    omega
  have h := (margin (r := r) (k := k) (q := x t) (e := e) total).1
  unfold payment
  omega

def gross (n H r k e : Nat) (x : Plan) (t : Nat) :=
  r * served n x t H + payment n r k e (held x t H) (x t)

-- A provider allowed to follow the agreed plan or stop forever
-- cannot be within e of completion's payoff at an incomplete stop.
theorem no_profitable_stop (ok : Legal n H c x) (done : Closed n H r b k e x)
    {t : Nat} (ht : t ≤ H) (miss : x t ≠ n) :
    gross n H r k e x t + k*x H + e < gross n H r k e x H + k*x t := by
  unfold gross
  rw [income ok ht, income ok (Nat.le_refl H), prize, if_neg miss,
      prize, if_pos done.1]
  omega

#print axioms stop_liquid
#print axioms settle
#print axioms income
#print axioms no_profitable_stop

end RescuePool
