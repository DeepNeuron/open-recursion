import Caps

namespace Precaution

/-- Positive mass on the uncapped action is ruled out separately. -/
inductive Action
  | light | medium | strong | sealed | stop
  deriving DecidableEq
open Action

def fee : Action → Nat
  | light => 2 | medium => 4 | strong => 5 | sealed => 9 | stop => 12

def cap : Action → Nat
  | light => 16 | medium => 10 | strong => 6 | sealed => 3 | stop => 0

abbrev Plan := List Action
def fees (p : Plan) := (p.map fee).sum
def caps (p : Plan) := (p.map cap).sum
def total (p : Plan) (xs : List Nat) := fees p + residual (p.map cap) xs
def loss (a : Action) (xs : List Nat) := fee a + clipped (cap a) xs

/-- Budget in total ticks for equally likely tickets. Compare with each
hindsight choice, including proceeding without protection. -/
def Covers (n : Nat) (p : Plan) (b : Nat) : Prop :=
  ∀ xs : List Nat, xs.length = n →
    total p xs ≤ p.length * xs.sum + b ∧
    ∀ a : Action, total p xs ≤ p.length * loss a xs + b

def oracle (n : Nat) := if n = 1 then 11 else 12

theorem high_oracle (n : Nat) (hn : 1 ≤ n) (a : Action) :
    oracle n ≤ fee a + n * cap a := by
  cases a <;> simp [oracle, fee, cap] <;> split <;> omega

theorem high_profile (p : Plan) (n : Nat) :
    total p (List.replicate n 16) = fees p + n * caps p := by
  unfold total caps
  rw [saturation]
  intro r hr
  obtain ⟨a, _, rfl⟩ := List.mem_map.mp hr
  cases a <;> decide

def Endpoints (n : Nat) (p : Plan) (b : Nat) : Prop :=
  fees p ≤ b ∧ fees p + n * caps p ≤ p.length * oracle n + b

theorem two_states (n : Nat) (p : Plan) (b : Nat)
    (low : total p (List.replicate n 0) ≤ p.length * (List.replicate n 0).sum + b)
    (high : ∀ a, total p (List.replicate n 16) ≤
      p.length * loss a (List.replicate n 16) + b) : Endpoints n p b := by
  constructor
  · have z : (List.replicate n (0 : Nat)).sum = 0 := by
      induction n with
      | zero => rfl
      | succ m ih => simp [List.replicate_succ, ih]
    rw [z, Nat.mul_zero] at low
    unfold total at low
    omega
  · by_cases h : n = 1
    · specialize high strong
      rw [high_profile, loss, flat] at high
      simpa [fee, cap, oracle, h] using high
    · simpa [high_profile, loss, flat, fee, cap, oracle, h] using high stop

theorem sharp (n : Nat) (hn : 1 ≤ n) (p : Plan) (b : Nat) :
    Covers n p b ↔ Endpoints n p b := by
  constructor
  · intro h
    exact two_states n p b (h _ (List.length_replicate ..)).1
      (h _ (List.length_replicate ..)).2
  · rintro ⟨lo, hi⟩ xs hx
    constructor
    · have h := residual_raw (p.map cap) xs
      rw [List.length_map] at h
      unfold total
      omega
    · intro a
      have h := Nat.mul_le_mul_left p.length (high_oracle n hn a)
      have high : fees p + xs.length * (p.map cap).sum ≤
          (p.map cap).length * (fee a + xs.length * cap a) + b := by
        rw [List.length_map, hx]
        exact Nat.le_trans hi (Nat.add_le_add_right h b)
      simpa only [List.length_map] using vs_cap (p.map cap) xs (cap a) (fee a) (fees p) b lo high

#print axioms high_oracle
#print axioms two_states
#print axioms sharp
end Precaution
