import Std

/-!
GAIA-004-CA. Recovery after a single shock in an integer commons.
An active unit is an exploitative claim. Ending a claim removes no person.
The two outside budgets have identical physical effects and distinct sources.
-/

namespace Gaia.Attractors

abbrev Curve := Nat → Nat

/-- At positive loads up to k there is spare ordinary capacity even at peak growth.
Above k, peak growth can absorb all ordinary capacity. -/
def Cut (cap growth : Curve) (k : Nat) : Prop :=
  ∀ x, 0 < x → (x ≤ k ↔ growth x < cap x)

/-- The defender observes growth before responding. All budgets are upper bounds.
Ordinary capacity renews. Donations v and involuntary taking f do not. -/
def Wins (cap growth : Curve) (x v f : Nat) : Nat → Prop
  | 0 => x = 0
  | t + 1 => x = 0 ∨ ∀ a, a ≤ growth x →
      ∃ d u s : Nat, d ≤ cap x ∧ u ≤ v ∧ s ≤ f ∧ d + u + s ≤ x + a ∧
        Wins cap growth (x + a - (d + u + s)) (v - u) (f - s) t

def need (cap growth : Curve) (k x : Nat) : Nat :=
  if x ≤ k then 0 else x + growth x - cap x - k

variable {cap growth : Curve} {k x v f t : Nat}

theorem cleared (cap growth : Curve) (v f t : Nat) : Wins cap growth 0 v f t := by
  cases t with
  | zero => exact rfl
  | succ => exact Or.inl rfl

/-- Inside the cut, use only ordinary capacity and lose at least one active
unit per nonempty round, whatever the growth sequence. -/
theorem drain (h : Cut cap growth k) (inside : x ≤ k) (time : x ≤ t) :
    Wins cap growth x v f t := by
  induction t generalizing x with
  | zero => simp [Wins, show x = 0 by omega]
  | succ t ih =>
    by_cases empty : x = 0
    · exact Or.inl empty
    right
    intro a ha
    have slack := (h x (by omega)).mp inside
    refine ⟨min (cap x) (x + a), 0, 0, by omega, by omega, by omega, by omega, ?_⟩
    simp only [Nat.sub_zero, Nat.add_zero]
    apply ih <;> omega

/-- On the branch with peak arrivals every round, crossing into the basin
requires paying at least the distance to it, even if payments are delayed. -/
theorem distance_bound (h : Cut cap growth k) (w : Wins cap growth x v f t) :
    x ≤ k + v + f := by
  induction t generalizing x v f with
  | zero => simp [Wins] at w; omega
  | succ t ih =>
    by_cases inside : x ≤ k
    · omega
    have tight := mt (h x (by omega)).mpr inside
    rw [Wins] at w
    rcases w with hz | respond
    · omega
    obtain ⟨d, u, s, hd, hu, hs, _, next⟩ := respond (growth x) (by omega)
    have bound := ih next
    omega

/-- The first round's overload must be paid too. No finite horizon can evade it. -/
theorem necessary (h : Cut cap growth k) (w : Wins cap growth x v f t) :
    need cap growth k x ≤ v + f := by
  unfold need
  split
  · omega
  cases t with
  | zero => simp [Wins] at w; omega
  | succ t =>
    rw [Wins] at w
    rcases w with hz | respond
    · omega
    obtain ⟨d, u, s, hd, hu, hs, _, next⟩ := respond (growth x) (by omega)
    have bound := distance_bound h next
    omega

/-- A single initial top-up suffices. Use the donation first and then drain. -/
theorem sufficient (h : Cut cap growth k) (funded : need cap growth k x ≤ v + f) :
    Wins cap growth x v f (x + 1) := by
  by_cases inside : x ≤ k
  · exact drain h inside (by omega)
  simp only [need, if_neg inside] at funded
  right
  intro a ha
  let d := min (cap x) (x + a)
  let extra := x + a - d - k
  let u := min extra v
  let s := extra - u
  have paid : extra ≤ v + f := by unfold extra d; omega
  have splitFunds : u + s = extra := by unfold s u; omega
  have affordable : d + extra ≤ x + a := by unfold extra d; omega
  have enters : x + a - (d + extra) ≤ k := by unfold extra; omega
  refine ⟨d, u, s, by unfold d; omega, by unfold u; omega,
    by unfold s u; omega, by omega, ?_⟩
  apply drain h <;> omega

theorem exact_budget (h : Cut cap growth k) :
    (∃ t, Wins cap growth x v f t) ↔ need cap growth k x ≤ v + f := by
  constructor
  · rintro ⟨t, w⟩
    exact necessary h w
  · intro funded
    exact ⟨x + 1, sufficient h funded⟩

/-- Clean recovery forbids taking on every branch and at every date. -/
theorem clean_iff (h : Cut cap growth k) :
    (∃ t, Wins cap growth x v 0 t) ↔ need cap growth k x ≤ v := by
  simpa using (exact_budget (x := x) (v := v) (f := 0) h)

theorem basin (h : Cut cap growth k) :
    (∃ t, Wins cap growth x 0 0 t) ↔ x ≤ k := by
  rw [clean_iff h]
  unfold need
  split
  · omega
  next outside =>
    have tight := mt (h x (by omega)).mpr outside
    omega

/-- At a fixed voluntary budget, this is the minimum forced budget for physical
clearance. This identity grants no permission to take anything. -/
theorem shortfall (h : Cut cap growth k) :
    (∃ t, Wins cap growth x v f t) ↔ need cap growth k x - v ≤ f := by
  rw [exact_budget h]
  omega

def capacity (b : Nat) : Curve := fun x => b - x
def peak (g : Nat) : Curve := fun _ => g

theorem linear_cut (b g : Nat) : Cut (capacity b) (peak g) (b - g - 1) := by
  intro x hx
  unfold capacity peak
  omega

theorem linear_basin (b g x : Nat) :
    (∃ t, Wins (capacity b) (peak g) x 0 0 t) ↔ x = 0 ∨ x + g < b := by
  rw [basin (linear_cut b g)]
  omega

/-- Peak-growth map under maximum ordinary effort, with zero absorbing. -/
def step (b g x : Nat) : Nat := if x = 0 then 0 else x + g - (b - x)

theorem fixed_boundary (b g x : Nat) (eq : x + g = b) : step b g x = x := by
  unfold step
  split <;> omega

theorem overload (b g x : Nat) (positive : 0 < g) (over : b < x + g) (hx : 0 < x) :
    x < step b g x := by
  unfold step
  split <;> omega

/-- One further unit after each round sustains activity even though the
initial shock alone is in the basin. -/
theorem repeated_shock :
    (∃ t, Wins (capacity 6) (peak 2) 3 0 0 t) ∧ step 6 2 3 + 1 = 3 := by
  exact ⟨(linear_basin 6 2 3).mpr (by decide), by decide⟩

/-- A valid completed history. Record all loads and the actual cumulative
taking, with no terminal erasure. Same move constraints as Wins. -/
inductive History (cap growth : Curve) : Nat → Nat → Nat → List Nat → Nat → Prop
  | done (v f : Nat) : History cap growth 0 v f [0] 0
  | act {x v f a d u s z : Nat} {tail : List Nat} :
      0 < x → a ≤ growth x → d ≤ cap x → u ≤ v → s ≤ f → d + u + s ≤ x + a →
      History cap growth (x + a - (d + u + s)) (v - u) (f - s) tail z →
      History cap growth x v f (x :: tail) (s + z)

/-- Even the complete load history and both starting budgets cannot certify
zero taking. The two histories also share the same sequence of arrivals. -/
theorem source_is_hidden :
    ¬ ∃ audit : List Nat → Bool, ∀ loads z,
        History (capacity 6) (peak 2) 4 1 1 loads z →
        (audit loads = true ↔ z = 0) := by
  have tail (v f : Nat) : History (capacity 6) (peak 2) 3 v f [3, 2, 0] 0 := by
    refine .act (a := 2) (d := 3) (u := 0) (s := 0) (z := 0)
      (by decide) (by decide) (by decide) (Nat.zero_le _) (Nat.zero_le _) (by decide) ?_
    refine .act (a := 2) (d := 4) (u := 0) (s := 0) (z := 0)
      (by decide) (by decide) (by decide) (Nat.zero_le _) (Nat.zero_le _) (by decide) ?_
    exact .done _ _
  have gift : History (capacity 6) (peak 2) 4 1 1 [4, 3, 2, 0] 0 :=
    .act (a := 2) (d := 2) (u := 1) (s := 0) (z := 0)
      (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (tail 0 1)
  have levy : History (capacity 6) (peak 2) 4 1 1 [4, 3, 2, 0] 1 :=
    .act (a := 2) (d := 2) (u := 0) (s := 1) (z := 0)
      (by decide) (by decide) (by decide) (by decide) (by decide) (by decide) (tail 1 0)
  rintro ⟨audit, correct⟩
  have bad := (correct _ _ levy).mp ((correct _ _ gift).mpr rfl)
  contradiction

/-- If help activates only at load two, a larger shock can be easier to clear.
Such a system has no initial-interval basin. -/
def mobilize (x : Nat) := if x = 2 then 3 else 0

theorem disconnected :
    (∃ t, Wins mobilize (peak 1) 2 0 0 t) ∧ ¬ (∃ t, Wins mobilize (peak 1) 1 0 0 t) := by
  constructor
  · refine ⟨1, Or.inr ?_⟩
    intro a ha
    change a ≤ 1 at ha
    refine ⟨2 + a, 0, 0, ?_, by decide, by decide, by omega, ?_⟩
    · change 2 + a ≤ 3
      omega
    · simp [Wins]
  · rintro ⟨t, w⟩
    induction t with
    | zero => simp [Wins] at w
    | succ t ih =>
      rw [Wins] at w
      rcases w with hz | respond
      · contradiction
      obtain ⟨d, u, s, hd, hu, hs, _, next⟩ := respond 0 (Nat.zero_le _)
      change d ≤ 0 at hd
      simp [show d = 0 by omega, show u = 0 by omega, show s = 0 by omega] at next
      exact ih next

/-! Repeated shocks in the linear model. Each period adds r new active
claims, followed by m rounds. First consider peak growth and maximum effort. -/

def afterRounds (b g : Nat) : Nat → Nat → Nat
  | 0, x => x
  | m + 1, x => step b g (afterRounds b g m x)

theorem empty_stays (b g m : Nat) : afterRounds b g m 0 = 0 := by
  induction m with
  | zero => rfl
  | succ m ih => simp [afterRounds, ih, step]

/-- Adding load cannot reduce a positive residual. In fact the entire increment
survives because a larger load has weakly less ordinary capacity. -/
theorem survives (b g m x z : Nat) (pos : 0 < afterRounds b g m x) :
    afterRounds b g m x + z ≤ afterRounds b g m (x + z) := by
  induction m with
  | zero => exact Nat.le_refl _
  | succ m ih =>
    rw [afterRounds] at pos ⊢
    rw [afterRounds]
    have live : 0 < afterRounds b g m x := by
      unfold step at pos
      split at pos <;> omega
    have prev := ih live
    unfold step at pos ⊢
    rw [if_neg (Nat.ne_of_gt live)] at pos
    split <;> split <;> omega

/-- Under peak growth, even a defender choosing any ordinary response cannot
beat the residual from maximum effort. The relation records a whole block. -/
inductive PeakBlock (b g : Nat) : Nat → Nat → Nat → Prop
  | start (x : Nat) : PeakBlock b g 0 x x
  | more {m x y z : Nat} : PeakBlock b g m x y →
      step b g y ≤ z → z ≤ (if y = 0 then 0 else y + g) → PeakBlock b g (m + 1) x z

theorem best_block {b g m x y : Nat} (run : PeakBlock b g m x y) :
    afterRounds b g m x ≤ y := by
  induction run with
  | start => exact Nat.le_refl _
  | more _ lower _ ih =>
    rw [afterRounds]
    apply Nat.le_trans _ lower
    unfold step
    split <;> split <;> omega

/-- A positive first residual forces at least linear accumulation for every
ordinary response under peak growth. -/
theorem accumulation {b g m r : Nat} {load : Nat → Nat}
    (blocks : ∀ n, PeakBlock b g m (r + load n) (load (n + 1)))
    (pos : 0 < afterRounds b g m r) (n : Nat) :
    n * afterRounds b g m r ≤ load n := by
  induction n with
  | zero => simp
  | succ n ih =>
    have low := best_block (blocks n)
    have keep := survives b g m r (load n) pos
    rw [Nat.succ_mul]
    omega

/-- With ordinary maximum response, any permitted arrival sequence does
at least as well as the peak sequence. Zero is absorbing between pulses. -/
theorem peak_bounds (b g : Nat) (arrivals : Nat → Nat) (valid : ∀ n, arrivals n ≤ g)
    (load : Nat → Nat) (run : ∀ n, load (n + 1) = step b (arrivals n) (load n))
    (m : Nat) : load m ≤ afterRounds b g m (load 0) := by
  induction m with
  | zero => exact Nat.le_refl _
  | succ m ih =>
    rw [run, afterRounds]
    have le := valid m
    unfold step
    split <;> split <;> omega

theorem bounded_iff_reset (b g m r : Nat) :
    (∃ (load : Nat → Nat) (bound : Nat), load 0 = 0 ∧
      (∀ n, PeakBlock b g m (r + load n) (load (n + 1))) ∧
      ∀ n, load n ≤ bound) ↔ afterRounds b g m r = 0 := by
  constructor
  · rintro ⟨load, bound, _, blocks, limited⟩
    apply Classical.byContradiction
    intro h
    have pos : 0 < afterRounds b g m r := by omega
    have low := accumulation blocks pos (bound + 1)
    have high := limited (bound + 1)
    have mul := Nat.mul_le_mul_left (bound + 1) (show 1 ≤ afterRounds b g m r from pos)
    rw [Nat.mul_one] at mul
    omega
  · intro reset
    refine ⟨fun _ => 0, 0, rfl, ?_, fun _ => Nat.le_refl _⟩
    intro n
    suffices best : PeakBlock b g m r (afterRounds b g m r) by
      rw [reset] at best
      exact best
    clear reset
    induction m with
    | zero => exact .start r
    | succ m ih =>
      refine .more ih (Nat.le_refl _) ?_
      rw [afterRounds]
      unfold step
      split <;> omega

end Gaia.Attractors
