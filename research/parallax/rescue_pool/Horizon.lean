import Pool

namespace RescuePool
open Bridge

-- Additional theorem. A conservative deadline witnesses existence.
-- This does not change an existing pledge or optimize its duration.
def deadline (n k e : Nat) := k*n + e + 2 + n

variable {n c r b k w e : Nat}

theorem one_seed (pop : 0 < n) (slots : 0 < c) (gain : r < b) (seed : k ≤ w) :
    Possible n (deadline n k e) c r b k w e := by
  let g := greedy n c (b-r) k w
  let T := k*n + e + 2
  have inc (t : Nat) : g t ≤ g (t+1) :=
    ((valid (n:=n) (H:=t+1) (c:=c) (d:=b-r) (k:=k) (w:=w)).2.2 t (by omega)).1
  have started (t : Nat) : 1 ≤ g (t+1) := by
    induction t with
    | zero =>
      apply (step ..).mpr
      rw [Nat.mul_one]
      omega
    | succ t ih => exact Nat.le_trans ih (inc _)
  have production (t : Nat) : t ≤ units g (t+1) := by
    induction t with
    | zero => omega
    | succ t ih =>
      rw [units]
      have := started t
      omega
  have rich (t : Nat) (ht : T ≤ t) : k*n + e < (b-r)*units g t := by
    have m := Nat.mul_le_mul_right (units g t) (show 1 ≤ b-r by omega)
    rw [Nat.one_mul] at m
    have h := production (t-1)
    unfold T at ht
    rw [show t-1+1 = t by omega] at h
    omega
  have grow (j : Nat) (hj : j ≤ n) : j ≤ g (T+j) := by
    induction j with
    | zero => omega
    | succ j ih =>
      have prev := ih (by omega)
      have all := rich (T+j+1) (by omega)
      have bill := Nat.mul_le_mul_left k hj
      change j+1 ≤ greedy n c (b-r) k w (T+j+1)
      apply (step ..).mpr
      change j+1 ≤ n ∧ j+1 ≤ g (T+j) + c ∧ k*(j+1) ≤ w + (b-r)*units g (T+j+1)
      omega
  apply possible_iff.mpr
  apply close_net.mpr
  exact ⟨Nat.le_antisymm (bounded _).1 (grow n (Nat.le_refl _)), rich (T+n) (by omega)⟩

theorem finite_iff (pop : 0 < n) :
    (∃ H, Possible n H c r b k w e) ↔ 0 < c ∧ r < b ∧ k ≤ w := by
  constructor
  · rintro ⟨H, h⟩
    have start := seed_needed pop h
    obtain ⟨x, ok, _, done⟩ := h
    refine ⟨?_, positive done, start⟩
    have bound := envelope ok H (Nat.le_refl _)
    have fin := done.1
    by_cases z : c = 0
    · rw [early, z, Nat.zero_mul] at bound
      omega
    · omega
  · rintro ⟨slots, gain, seed⟩
    exact ⟨_, one_seed pop slots gain seed⟩

-- A finite fee f on success can be funded separately from the provider's
-- e+1 premium. The lender receives no fee on an incomplete stop.
def WithFee (n H c r b k w e f : Nat) : Prop :=
  ∃ x, Legal n H c x ∧ Cash H r b k w x ∧ x H = n ∧
    r*units x H + k*n + (e+1) + f ≤ b*units x H

theorem fee_iff {H f : Nat} :
    WithFee n H c r b k w e f ↔ Possible n H c r b k w (e+f) := by
  unfold WithFee Possible Closed
  constructor
  · rintro ⟨x, ok, cash, fin, h⟩
    exact ⟨x, ok, cash, fin, by omega⟩
  · rintro ⟨x, ok, cash, fin, h⟩
    exact ⟨x, ok, cash, fin, by omega⟩

theorem finite_fee_iff {f : Nat} (pop : 0 < n) :
    (∃ H, WithFee n H c r b k w e f) ↔ 0 < c ∧ r < b ∧ k ≤ w := by
  simp only [fee_iff]
  exact finite_iff pop

#print axioms fee_iff
#print axioms finite_fee_iff
#print axioms one_seed
#print axioms finite_iff

end RescuePool
