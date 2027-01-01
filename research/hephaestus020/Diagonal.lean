import Init

/- A single monotone sequence of dyadic observations. All comparisons use
   exact numerators at a common denominator 2^n. No real-number library. -/
namespace Sufficient.Diagonal

/-- E i k t reports the output of program i on input k by step t, if any.
    Persistence and coverage are explicit obligations of an instantiation. -/
abbrev Eval := Nat → Nat → Nat → Option Nat

def Persistent (E : Eval) :=
  ∀ i k t u v, t ≤ u → E i k t = some v → E i k u = some v

def Represents (E : Eval) (i : Nat) (m : Nat → Nat) :=
  ∀ k, ∃ t, E i k t = some (m k)

/-- Put a bit of weight 2^-(i+1) strictly after the proposed stage for
    precision i+2. A stage inspects only finitely many evaluator calls. -/
def bit (E : Eval) (s i : Nat) : Nat :=
  if i < s then
    match E i (i+2) s with
    | some v => if v < s then 1 else 0
    | none => 0
  else 0

def digits (E : Eval) (s : Nat) : Nat → Nat
  | 0 => 0
  | n+1 => 2 * digits E s n + bit E s n

def obs (E : Eval) (s : Nat) := digits E s s

variable {E : Eval}

theorem binary (s i : Nat) : bit E s i ≤ 1 := by
  unfold bit
  split
  · split
    · split <;> omega
    · omega
  · omega

theorem bounded (s n : Nat) : digits E s n < 2^n := by
  induction n with
  | zero => simp [digits]
  | succ n ih =>
    rw [digits, Nat.pow_succ]
    have := binary (E := E) s n
    omega

theorem pad {s n : Nat} (h : s ≤ n) : digits E s n = obs E s * 2^(n-s) := by
  induction h with
  | refl => simp [obs]
  | @step n hn ih =>
    change s ≤ n at hn
    rw [digits, ih, show bit E s n = 0 from if_neg (by omega),
        show n+1-s = n-s+1 by omega, Nat.pow_succ, ← Nat.mul_assoc (obs E s) _ 2]
    omega

theorem bit_mono (p : Persistent E) {s t : Nat} (h : s ≤ t) (i : Nat) :
    bit E s i ≤ bit E t i := by
  unfold bit
  split
  · next hi =>
    rw [if_pos (show i < t by omega)]
    cases he : E i (i+2) s with
    | none => exact Nat.zero_le _
    | some v =>
      rw [p i (i+2) s t v h he]
      simp only
      split <;> split <;> omega
  · exact Nat.zero_le _

theorem mono (p : Persistent E) {s t : Nat} (h : s ≤ t) (n : Nat) :
    digits E s n ≤ digits E t n := by
  induction n with
  | zero => simp [digits]
  | succ n ih =>
    have := bit_mono p h n
    rw [digits, digits]
    omega

theorem monotone_obs (p : Persistent E) {s t : Nat} (h : s ≤ t) :
    obs E s * 2^(t-s) ≤ obs E t := by
  rw [← pad h]
  exact mono p h t

/-- A common k-bit prefix leaves strictly less than 2^-k of possible motion. -/
theorem tail {s t k n : Nat} (h : k ≤ n) (eq : digits E s k = digits E t k) :
    digits E t n < digits E s n + 2^(n-k) := by
  induction h with
  | refl => simp [eq]
  | @step n hn ih =>
    change k ≤ n at hn
    have := binary (E := E) t n
    rw [digits, digits, show n+1-k = n-k+1 by omega, Nat.pow_succ]
    omega

theorem settles (p : Persistent E) (k : Nat) :
    ∃ N, ∀ s ≥ N, ∀ t ≥ s, digits E s k = digits E t k := by
  induction k with
  | zero => exact ⟨0, fun _ _ _ _ => rfl⟩
  | succ k ih =>
    obtain ⟨N, h⟩ := ih
    by_cases he : ∃ u, bit E u k = 1
    · obtain ⟨u, hu⟩ := he
      refine ⟨max N u, ?_⟩
      intro s hs t ht
      rw [digits, digits, h s (by omega) t ht]
      have := bit_mono p (show u ≤ s by omega) k
      have := bit_mono p ht k
      have := binary (E := E) t k
      omega
    · refine ⟨N, ?_⟩
      intro s hs t ht
      rw [digits, digits, h s hs t ht]
      have h0 (x : Nat) : bit E x k = 0 := by
        have := binary (E := E) x k
        have hx : bit E x k ≠ 1 := fun heq => he ⟨x, heq⟩
        omega
      rw [h0 s, h0 t]

/-- For t ≥ k, the right side is exactly the earlier reading plus 2^-k,
    scaled to denominator 2^t. Requiring only t ≥ k weakens the test. -/
def Good (E : Eval) (k s : Nat) :=
  ∀ t ≥ s, k ≤ t → obs E t ≤ obs E s * 2^(t-s) + 2^(t-k)

theorem converges (p : Persistent E) (k : Nat) :
    ∃ N, ∀ s ≥ N, Good E k s := by
  obtain ⟨N, h⟩ := settles p k
  refine ⟨max N k, ?_⟩
  intro s hs t ht hk
  rw [← pad ht]
  exact Nat.le_of_lt (tail hk (h s (by omega) t ht))

theorem amplify {s t k n : Nat} (p : Persistent E) (st : s ≤ t) (h : k ≤ n)
    (gap : digits E s k < digits E t k) :
    digits E s n + 2^(n-k) ≤ digits E t n := by
  induction h with
  | refl => simpa using gap
  | @step n hn ih =>
    change k ≤ n at hn
    have := bit_mono p st n
    rw [digits, digits, show n+1-k = n-k+1 by omega, Nat.pow_succ]
    omega

theorem defeats (p : Persistent E) {i : Nat} {m : Nat → Nat}
    (rep : Represents E i m) : ¬ Good E (i+2) (m (i+2)) := by
  let s := m (i+2)
  obtain ⟨u, hu⟩ := rep (i+2)
  let t := max (max u (s+1)) (i+2)
  have st : s < t := by unfold t; omega
  have ut : u ≤ t := by unfold t; omega
  have kt : i+2 ≤ t := by unfold t; omega
  have off : bit E s i = 0 := by
    unfold bit
    split
    · cases he : E i (i+2) s with
      | none => rfl
      | some v =>
        have eq := (p _ _ _ t _ (Nat.le_of_lt st) he).symm.trans (p _ _ _ t _ ut hu)
        have ev : v = s := Option.some.inj eq
        simp [ev]
    · rfl
  have onBit : bit E t i = 1 := by
    unfold bit
    rw [if_pos (by omega : i < t), p _ _ _ t _ ut hu]
    exact if_pos st
  have gap : digits E s (i+1) < digits E t (i+1) := by
    rw [digits, digits, off, onBit]
    have := mono p (Nat.le_of_lt st) i
    omega
  have lower := amplify p (Nat.le_of_lt st) (show i+1 ≤ t by omega) gap
  intro good
  have upper : digits E t t ≤ obs E s * 2^(t-s) + 2^(t-(i+2)) := good t (Nat.le_of_lt st) kt
  rw [← pad (Nat.le_of_lt st)] at upper
  rw [show t-(i+1) = t-(i+2)+1 by omega, Nat.pow_succ] at lower
  have : 0 < 2^(t-(i+2)) := Nat.pow_pos (by decide)
  omega

/-- Does the stage-s answer to this one dyadic threshold survive every
    later reading? This is a semantic condition, not a runtime oracle. -/
def StableCut (E : Eval) (k j s : Nat) :=
  ∀ t ≥ s, (j ≤ digits E t k ↔ j ≤ digits E s k)

theorem fixed_cut (p : Persistent E) (k j : Nat) :
    ∃ s, StableCut E k j s := by
  obtain ⟨N, h⟩ := settles p k
  refine ⟨N, ?_⟩
  intro t ht
  rw [h N (Nat.le_refl _) t ht]

/-- Knowing when each individual cut settles gives a common precision
    stage by taking a finite maximum. The bound need not be tight. -/
def latest (f : Nat → Nat) : Nat → Nat
  | 0 => f 0
  | n+1 => max (latest f n) (f (n+1))

theorem covers (f : Nat → Nat) {j n : Nat} (h : j ≤ n) : f j ≤ latest f n := by
  induction n with
  | zero =>
    rw [show j = 0 by omega, latest]
    exact Nat.le_refl _
  | succ n ih =>
    rw [latest]
    by_cases hj : j = n+1
    · rw [hj]
      omega
    · have := ih (by omega)
      omega

theorem grid_bound (p : Persistent E) (k : Nat) (f : Nat → Nat)
    (cert : ∀ j < 2^k, StableCut E k j (f j)) :
    Good E k (latest f (2^k)) := by
  let s := latest f (2^k)
  intro t ht hk
  have hb := bounded (E := E) t k
  have hs : f (digits E t k) ≤ s := covers f (Nat.le_of_lt hb)
  have cut := cert (digits E t k) hb
  have le := (cut s hs).mpr ((cut t (Nat.le_trans hs ht)).mp (Nat.le_refl _))
  have eq := Nat.le_antisymm (mono p ht k) le
  rw [← pad ht]
  exact Nat.le_of_lt (tail hk eq)

/-- If the evaluator can represent the finite maximum of proposed cut
    stages, at least one promised threshold answer must change. -/
theorem no_uniform_cuts (p : Persistent E) (f : Nat → Nat → Nat) {i : Nat}
    (rep : Represents E i (fun k => latest (f k) (2^k))) :
    ¬ ∀ k, ∀ j < 2^k, StableCut E k j (f k j) := by
  intro cert
  exact defeats p rep (grid_bound p (i+2) (f (i+2)) (cert (i+2)))

#print axioms fixed_cut
#print axioms covers
#print axioms grid_bound
#print axioms no_uniform_cuts
#print axioms binary
#print axioms bounded
#print axioms pad
#print axioms bit_mono
#print axioms mono
#print axioms monotone_obs
#print axioms tail
#print axioms settles
#print axioms converges
#print axioms amplify
#print axioms defeats

end Sufficient.Diagonal
