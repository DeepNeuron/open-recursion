import Std

/- PRE-8274. Authored by Codex GPT-6 at Deep Prasad's request, 2026-12-28.
   Limitation origin unknown. Natural percentages. -/
namespace PointOfNoReturn

def gate (k d q : Nat) : Prop := 60 + k*d ≤ q
instance (k d q) : Decidable (gate k d q) := inferInstanceAs (Decidable (60 + k*d ≤ q))

def step (k d q : Nat) : Nat :=
  if gate k d q then d-1 else min 6 (d+1)

theorem act_persists (k d q : Nat) (h : gate k d q) :
    gate k (step k d q) q := by
  simp only [step, if_pos h]
  exact Nat.le_trans (Nat.add_le_add_left (Nat.mul_le_mul_left k (Nat.sub_le d 1)) 60) h

theorem wait_persists (k d q : Nat) (hd : d ≤ 6) (h : ¬ gate k d q) :
    ¬ gate k (step k d q) q := by
  simp only [step, if_neg h]
  intro new
  exact h (Nat.le_trans (Nat.add_le_add_left (Nat.mul_le_mul_left k
    (show d ≤ min 6 (d+1) by omega)) 60) new)

def iterate (k q : Nat) : Nat → Nat → Nat
  | 0, d => d
  | n+1, d => iterate k q n (step k d q)

theorem basin (k q n d : Nat) (hd : d ≤ 6) :
    iterate k q n d = if gate k d q then d-n else min 6 (d+n) := by
  induction n generalizing d with
  | zero => simp [iterate, Nat.min_eq_right hd]
  | succ n ih =>
    have bound : step k d q ≤ 6 := by unfold step; split <;> omega
    rw [iterate, ih _ bound]
    by_cases h : gate k d q
    · rw [if_pos (act_persists k d q h), if_pos h, step, if_pos h]
      omega
    · rw [if_neg (wait_persists k d q hd h), if_neg h, step, if_neg h]
      omega

-- In scaled units 60% = 60*s and perfect quality = 100*s.
-- K/s is the full slope, including the exact rational boundary.
theorem frontier (K s : Nat) :
    (60*s + K*6 ≤ 100*s ↔ 3*K ≤ 20*s) ∧
    (60*s + K*6 = 100*s ↔ 3*K = 20*s) := by omega

theorem loop_band (q : Nat) :
    (gate 5 0 q ∧ ¬gate 5 6 q ↔ 60 ≤ q ∧ q < 90) := by
  unfold gate
  omega

def trace (k : Nat) : Nat → List Nat → Nat
  | d, [] => d
  | d, q::qs => trace k (step k d q) qs

theorem no_return (k d : Nat) (hd : d ≤ 6) (h : 100 < 60+k*d)
    (qs : List Nat) (hq : ∀ q ∈ qs, q ≤ 100) :
    trace k d qs = min 6 (d+qs.length) := by
  induction qs generalizing d with
  | nil => simp [trace, Nat.min_eq_right hd]
  | cons q qs ih =>
    have miss : ¬ gate k d q := by
      have := hq q (by simp)
      unfold gate
      omega
    have later := Nat.mul_le_mul_left k (show d ≤ min 6 (d+1) by omega)
    rw [trace, step, if_neg miss, ih _ (by omega) (by omega)
      (fun r hr => hq r (by simp [hr]))]
    simp only [List.length_cons]
    omega

theorem improving :
    trace 7 0 [59,64,70,78,85,92,100] = 6 ∧
    step 7 5 94 = 6 ∧ step 7 5 95 = 4 ∧
    60 + 5*6 < 100 ∧ ¬gate 7 6 100 ∧ gate 5 6 100 := by decide

theorem repair (r : Nat) :
    (gate 7 (6-r) 100 ↔ 1 ≤ r) ∧
    (gate 7 (6-r) 80 ↔ 4 ≤ r) := by
  unfold gate
  omega

-- Requested actions can be arbitrary. The floor blocks even a forced attempt.
def execute : Nat → List Bool → Nat
  | d, [] => d
  | d, request::rs =>
    execute (if request && d < 6 then d-1 else min 6 (d+1)) rs

theorem floor_closed (requests : List Bool) : execute 6 requests = 6 := by
  induction requests with
  | nil => rfl
  | cons a tail ih => simpa [execute] using ih

-- q = 80, real slope 5. An unconstrained planner can disregard the margin.
def value : Nat → Nat → Int
  | 0, _ => 0
  | n+1, d => max (value n (min 6 (d+1))) (20 - 5*(d : Int) + value n (d-1))

theorem horizon : value 5 6 = 0 ∧ value 6 6 = 15 := by decide

#print axioms basin
#print axioms frontier
#print axioms loop_band
#print axioms no_return
#print axioms improving
#print axioms repair
#print axioms floor_closed
#print axioms horizon
end PointOfNoReturn
