import Bridge

namespace RescuePool
open Bridge

-- x t counts completed setups. A setup starts earning in the next period.
def units (x : Plan) : Nat → Nat
  | 0 => 0
  | t+1 => units x t + x t

-- w is returnable capital. It enters the prefix constraint only.
def Cash (H r b k w : Nat) (x : Plan) : Prop :=
  ∀ t ≤ H, r * units x t + k * x t ≤ w + b * units x t

def Closed (n H r b k e : Nat) (x : Plan) : Prop :=
  x H = n ∧ r * units x H + k*n + e < b * units x H

def Possible (n H c r b k w e : Nat) : Prop :=
  ∃ x, Legal n H c x ∧ Cash H r b k w x ∧ Closed n H r b k e x

-- d = b - r. Only positive net receipts can fund a strict premium.
def limit (n c k count funds : Nat) :=
  if k = 0 then min n (count+c) else min (min n (count+c)) (funds/k)

theorem within {n c k count funds z : Nat} :
    z ≤ limit n c k count funds ↔ z ≤ n ∧ z ≤ count+c ∧ k*z ≤ funds := by
  by_cases free : k = 0
  · simp [limit, free, Nat.le_min]
  · simp only [limit, free, ↓reduceIte, Nat.le_min,
      Nat.le_div_iff_mul_le (Nat.pos_of_ne_zero free), Nat.mul_comm z k, and_assoc]

-- State is (setups, independent recipient-periods). Reinvest receipts
-- before buying new setups. The limit applies to total setups to date.
def run (n c d k w : Nat) : Nat → Nat × Nat
  | 0 => (0,0)
  | t+1 =>
    let old := run n c d k w t
    let a := old.2 + old.1
    (limit n c k old.1 (w + d*a), a)

def greedy (n c d k w : Nat) (t : Nat) := (run n c d k w t).1

variable {n c d k w H r b e : Nat} {x : Plan}

theorem ledger (t : Nat) :
    (run n c d k w t).2 = units (greedy n c d k w) t := by
  induction t with
  | zero => rfl
  | succ t ih => simp only [run, units, ih, greedy]

theorem step (t z : Nat) :
    z ≤ greedy n c d k w (t+1) ↔
    z ≤ n ∧ z ≤ greedy n c d k w t + c ∧
    k*z ≤ w + d * units (greedy n c d k w) (t+1) := by
  simp only [greedy, run, within, units, ← ledger]

theorem bounded (t : Nat) :
    greedy n c d k w t ≤ n ∧
    k * greedy n c d k w t ≤ w + d * units (greedy n c d k w) t := by
  cases t with
  | zero => simp [greedy, run]
  | succ t =>
    have h := (@step n c d k w t _).mp (Nat.le_refl _)
    exact ⟨h.1, h.2.2⟩

theorem valid : Legal n H c (greedy n c d k w) := by
  refine ⟨rfl, fun t _ => (bounded t).1, ?_⟩
  intro t _
  have h := (@step n c d k w t _).mp (Nat.le_refl _)
  refine ⟨(step ..).mpr ⟨(bounded t).1, by omega, ?_⟩, h.2.1⟩
  rw [units, Nat.mul_add]
  have := (@bounded n c d k w t).2
  omega

theorem cash_net (pos : r ≤ b) :
    Cash H r b k w x ↔ ∀ t ≤ H, k*x t ≤ w + (b-r)*units x t := by
  have eq (a : Nat) : b*a = r*a + (b-r)*a := by
    rw [← Nat.add_mul, Nat.add_sub_of_le pos]
  unfold Cash
  constructor <;> intro h t ht <;> have q := h t ht <;> have := eq (units x t) <;> omega

theorem close_net :
    Closed n H r b k e x ↔ x H = n ∧ k*n + e < (b-r)*units x H := by
  unfold Closed
  rw [Nat.sub_mul]
  omega

-- Every affordable plan is dominated in both state coordinates.
theorem dominates (ok : Legal n H c x) (cash : Cash H r b k w x) (pos : r ≤ b)
    (t : Nat) (ht : t ≤ H) :
    x t ≤ greedy n c (b-r) k w t ∧
    units x t ≤ units (greedy n c (b-r) k w) t := by
  induction t with
  | zero => simp [ok.1, greedy, run, units]
  | succ t ih =>
    obtain ⟨count, amt⟩ := ih (by omega)
    have more := Nat.add_le_add amt count
    refine ⟨(step ..).mpr ⟨ok.2.1 _ ht, ?_, ?_⟩, more⟩
    · have := (ok.2.2 t ht).2
      omega
    · exact Nat.le_trans ((cash_net pos).mp cash _ ht)
        (Nat.add_le_add_left (Nat.mul_le_mul_left _ more) _)

theorem positive (h : Closed n H r b k e x) : r < b := by
  by_cases pos : r < b
  · exact pos
  · have := (close_net.mp h).2
    rw [Nat.sub_eq_zero_of_le (by omega : b ≤ r), Nat.zero_mul] at this
    omega

theorem possible_iff :
    Possible n H c r b k w e ↔ Closed n H r b k e (greedy n c (b-r) k w) := by
  constructor
  · rintro ⟨x, ok, cash, done⟩
    have pos := Nat.le_of_lt (positive done)
    obtain ⟨count, amt⟩ := dominates ok cash pos H (Nat.le_refl _)
    obtain ⟨fin, rich⟩ := close_net.mp done
    have := (@bounded n c (b-r) k w H).1
    exact close_net.mpr ⟨by omega, Nat.lt_of_lt_of_le rich (Nat.mul_le_mul_left _ amt)⟩
  · intro done
    exact ⟨_, valid, (cash_net (Nat.le_of_lt (positive done))).mpr
      (fun t _ => (bounded t).2), done⟩

-- No search beyond k*n is needed. With this much working capital,
-- maximal physical speed is affordable whenever any plan closes.
theorem full_reserve :
    (∃ w, Possible n H c r b k w e) ↔
      Cash H r b k (k*n) (early n c) ∧ Closed n H r b k e (early n c) := by
  constructor
  · rintro ⟨_, x, ok, _, done⟩
    have pos := Nat.le_of_lt (positive done)
    have bound (t : Nat) (ht : t ≤ H) : x t ≤ early n c t := by
      have h := envelope ok t ht
      rw [done.1] at h
      exact h
    have area (t : Nat) (ht : t ≤ H) : units x t ≤ units (early n c) t := by
      induction t with
      | zero => exact Nat.le_refl _
      | succ t ih => exact Nat.add_le_add (ih (by omega)) (bound t (by omega))
    constructor
    · apply (cash_net pos).mpr
      intro t _
      exact Nat.le_trans (Nat.mul_le_mul_left k (Nat.min_le_left n (c*t))) (by omega)
    · have := bound H (Nat.le_refl _)
      obtain ⟨fin, rich⟩ := close_net.mp done
      refine close_net.mpr ⟨?_, Nat.lt_of_lt_of_le rich
        (Nat.mul_le_mul_left _ (area H (Nat.le_refl _)))⟩
      unfold early at *
      omega
  · rintro ⟨cash, done⟩
    exact ⟨k*n, _, early_legal (Nat.le_refl _), cash, done⟩

theorem seed_needed (pos : 0 < n) (ok : Possible n H c r b k w e) : k ≤ w := by
  have fin := (possible_iff.mp ok).1
  apply Classical.byContradiction
  intro low
  have stuck (t : Nat) :
      greedy n c (b-r) k w t = 0 ∧ units (greedy n c (b-r) k w) t = 0 := by
    induction t with
    | zero => exact ⟨rfl, rfl⟩
    | succ t ih =>
      have no : units (greedy n c (b-r) k w) (t+1) = 0 := by
        rw [units, ih.2, ih.1]
      refine ⟨?_, no⟩
      have cap := (@bounded n c (b-r) k w (t+1)).2
      rw [no, Nat.mul_zero] at cap
      apply Classical.byContradiction
      intro nz
      have := Nat.mul_le_mul_left k (Nat.pos_of_ne_zero nz)
      rw [Nat.mul_one] at this
      omega
  have := (stuck H).1
  omega

-- At a permanent stop after t, already independent members still
-- contribute through H. The premium is reserved for completion only.
theorem tail_bound (ok : Legal n H c x) (t : Nat) (ht : t ≤ H) :
    units x H ≤ units x t + (H-t)*n := by
  have aux (i : Nat) (lo : t ≤ i) (hi : i ≤ H) :
      units x i ≤ units x t + (i-t)*n := by
    induction i with
    | zero => have : t = 0 := by omega
              subst t
              simp
    | succ i ih =>
      by_cases eq : t = i+1
      · simp [eq]
      have := ih (by omega) (by omega)
      have := ok.2.1 i (by omega)
      rw [units, show i+1-t = i-t+1 by omega, Nat.succ_mul]
      omega
  exact aux H ht (Nat.le_refl _)

theorem stop_repaid (ok : Legal n H c x) (done : Closed n H r b k e x)
    (t : Nat) (ht : t ≤ H) :
    k * x t ≤ (b-r) * (units x t + (H-t)*x t) := by
  rw [Nat.mul_add, ← Nat.mul_assoc]
  by_cases pays : k ≤ (b-r)*(H-t)
  · exact Nat.le_trans (Nat.mul_le_mul_right _ pays) (by omega)
  · have rich := Nat.lt_of_lt_of_le (close_net.mp done).2
      (Nat.mul_le_mul_left (b-r) (tail_bound ok t ht))
    rw [Nat.mul_add, ← Nat.mul_assoc] at rich
    have gap := Nat.mul_le_mul_right (n-x t) (Nat.le_of_not_ge pays)
    rw [Nat.mul_sub _ n (x t), Nat.mul_sub k n (x t)] at gap
    have := Nat.mul_le_mul_left k (ok.2.1 t ht)
    omega

-- Compensation never double counts the provider's old earnings.
-- The baseline is r*n*H. In a verified prefix, reimburse k per setup
-- and replace exactly r per missing dependent-period.
theorem baseline (ok : Legal n H c x) (t : Nat) (ht : t ≤ H) :
    service n x t + units x t = n*t := by
  induction t with
  | zero => simp [service, units]
  | succ t ih =>
    have := ih (by omega)
    have := ok.2.1 t (by omega)
    rw [service, units, Nat.mul_succ]
    omega

theorem margin {s a n H r k q e : Nat} (balance : s + a = n*H) :
    r*s + (r*a + k*q) = r*(n*H) + k*q ∧
    r*s + (r*a + k*q) + e < r*(n*H) + (e+1) + k*q := by
  have := congrArg (fun z => r*z) balance
  dsimp only at this
  rw [Nat.mul_add] at this
  omega

#print axioms possible_iff
#print axioms full_reserve
#print axioms seed_needed
#print axioms stop_repaid
#print axioms baseline
#print axioms margin

end RescuePool
