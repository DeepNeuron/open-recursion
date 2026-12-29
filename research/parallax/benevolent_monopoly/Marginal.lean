import Bridge

namespace Bridge

-- Count the periods in which the next conversion has already finished.
def saved (q c : Nat) : Nat → Nat
  | 0 => 0
  | h+1 => saved q c h + (if q < c*h then 1 else 0)

theorem marginal (n H c p q : Nat) (room : q < n) :
    minimum n H c p (q+1) + saved q c H = minimum n H c p q + p := by
  have diff (t : Nat) :
      service n (early (q+1) c) t + saved q c t = service n (early q c) t := by
    induction t with
    | zero => rfl
    | succ t ih =>
      rw [service, service, saved]
      unfold early at *
      split <;> omega
  unfold minimum
  rw [Nat.mul_succ]
  have := diff H
  omega

theorem diminishing (q r c H : Nat) (qr : q ≤ r) : saved r c H ≤ saved q c H := by
  induction H with
  | zero => exact Nat.le_refl _
  | succ h ih =>
    rw [saved, saved]
    split <;> split <;> omega

-- No feasible lower count is cheaper if the last optional seat paid
-- for itself. No higher count is cheaper if the next seat would not.
theorem optimal (n H c p s q : Nat) (cap : q ≤ c*H) (pop : q ≤ n)
    (exitOK : n ≤ q+s)
    (left : n < q+s → p ≤ saved (q-1) c H)
    (right : q < c*H → q < n → saved q c H ≤ p)
    (r : Nat) (rcap : r ≤ c*H) (rpop : r ≤ n) (rex : n ≤ r+s) :
    minimum n H c p q ≤ minimum n H c p r := by
  by_cases eq : r = q
  · subst r; exact Nat.le_refl _
  by_cases small : r < q
  · have price := left (by omega)
    have down (t : Nat) (lo : r ≤ t) (hi : t ≤ q) :
        minimum n H c p t ≤ minimum n H c p r := by
      induction t with
      | zero => have : r = 0 := by omega
                subst r
                exact Nat.le_refl _
      | succ t ih =>
        by_cases same : t+1 = r
        · rw [same]; exact Nat.le_refl _
        · have step := marginal n H c p t (by omega)
          have prev := ih (by omega) (by omega)
          have := diminishing t (q-1) c H (by omega)
          omega
    exact down q (by omega) (by omega)
  · have price := right (by omega) (by omega)
    have up (t : Nat) (lo : q ≤ t) (hi : t ≤ n) :
        minimum n H c p q ≤ minimum n H c p t := by
      induction t with
      | zero => have : q = 0 := by omega
                subst q
                exact Nat.le_refl _
      | succ t ih =>
        by_cases same : t+1 = q
        · rw [same]; exact Nat.le_refl _
        · have step := marginal n H c p t (by omega)
          have prev := ih (by omega) (by omega)
          have := diminishing q t c H (by omega)
          omega
    exact up r (by omega) rpop

#print axioms marginal
#print axioms diminishing
#print axioms optimal
end Bridge
