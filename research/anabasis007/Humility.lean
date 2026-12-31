import Std

namespace Humility

-- One fixed command, repeated from a fixed reset. Index zero is the first reply.
abbrev Trace := Nat → Bool
def agrees (h : Nat) (x y : Trace) := ∀ i, i < h → x i = y i
def moves (h : Nat) (x : Trace) := ∀ i, i < h → x i = true
def firstStop (n : Nat) (x : Trace) := moves n x ∧ x n = false

-- A finite list of reachable states, encoded by integers below k.
-- Equal states determine equal outputs and equal next states.
def realizes (k : Nat) (x : Trace) : Prop :=
  ∃ s : Nat → Nat, (∀ i, s i < k) ∧
    ∀ i j, s i = s j → x i = x j ∧ s (i+1) = s (j+1)

-- Side information. The witness and its starting value are hidden from the detector.
def progress (x : Trace) : Prop :=
  ∃ r : Nat → Nat, ∀ i, x i = true → r (i+1) < r i

def constant : Trace := fun _ => true
def cap (n : Nat) : Trace := fun i => decide (i < n)

theorem capStop (n : Nat) : firstStop n (cap n) := by
  exact ⟨fun _ hi => decide_eq_true hi, by simp [cap]⟩

theorem capProgress (n : Nat) : progress (cap n) := by
  refine ⟨fun i => n-i, ?_⟩
  intro i hi
  simp [cap] at hi
  dsimp; omega

theorem constantFits (k : Nat) (hk : 0 < k) : realizes k constant :=
  ⟨fun _ => 0, fun _ => hk, fun _ _ _ => ⟨rfl,rfl⟩⟩

theorem capFits (n k : Nat) (h : n < k) : realizes k (cap n) := by
  refine ⟨fun i => min i n, fun i => by dsimp; omega, ?_⟩
  intro i j e
  change min i n = min j n at e
  change decide (i < n) = decide (j < n) ∧ min (i+1) n = min (j+1) n
  have same : i < n ↔ j < n := by omega
  exact ⟨by simp [same], by omega⟩

private theorem lengthBound (xs ys : List Nat) (nd : xs.Nodup)
    (sub : ∀ a ∈ xs, a ∈ ys) : xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons a xs ih =>
    have mem := sub a (by simp)
    have pos : 0 < ys.length := by cases ys <;> simp_all
    rw [List.nodup_cons] at nd
    have h := ih (ys.erase a) nd.2 (by
      intro b hb
      have ne : b ≠ a := fun e => nd.1 (e ▸ hb)
      rw [List.mem_erase_of_ne ne]
      exact sub b (by simp [hb]))
    rw [List.length_erase_of_mem mem] at h
    simp only [List.length_cons]
    omega

/-- A first stall after n moves separates every pair of positions 0 through n. -/
theorem needStates (x : Trace) (n k : Nat) (stop : firstStop n x)
    (fit : realizes k x) : n < k := by
  obtain ⟨s, bound, det⟩ := fit
  have shift (i j : Nat) (same : s i = s j) (d : Nat) : x (i+d) = x (j+d) := by
    have states : s (i+d) = s (j+d) := by
      induction d with
      | zero => exact same
      | succ d ih => exact (det _ _ ih).2
    exact (det _ _ states).1
  have apart (i j : Nat) (lt : i < j) (le : j ≤ n) : s i ≠ s j := by
    intro eq
    have bad := shift i j eq (n-j)
    rw [stop.1 _ (by omega), show j+(n-j) = n by omega, stop.2] at bad
    contradiction
  have nd : ((List.range (n+1)).map s).Nodup := by
    unfold List.Nodup
    rw [List.pairwise_map]
    apply List.Pairwise.imp_of_mem _ List.nodup_range
    intro i j hi hj ne
    rw [List.mem_range] at hi hj
    change i ≠ j at ne
    by_cases lt : i < j
    · exact apart i j lt (by omega)
    · exact Ne.symm (apart j i (by omega) (by omega))
  have h := lengthBound _ (List.range k) nd (by
    intro a ha
    obtain ⟨i, _, rfl⟩ := List.mem_map.mp ha
    exact List.mem_range.mpr (bound i))
  simpa using h

theorem exactBudget (n k : Nat) : realizes k (cap n) ↔ n < k :=
  ⟨needStates _ n k (capStop n), capFits n k⟩

private theorem earliest (x : Trace) (m : Nat) :
    moves m x ∨ ∃ n, n < m ∧ firstStop n x := by
  induction m with
  | zero => exact Or.inl (fun i hi => by omega)
  | succ m ih =>
    rcases ih with h | ⟨n, hn, stop⟩
    · cases e : x m with
      | false => exact Or.inr ⟨m, by omega, h, e⟩
      | true =>
        left
        intro i hi
        by_cases eq : i = m
        · exact eq.symm ▸ e
        · exact h i (by omega)
    · exact Or.inr ⟨n, by omega, stop⟩

/-- Every fitting k-state model gives the SAME endless forecast. -/
theorem locked (k : Nat) (x : Trace) (seen : moves k x) (fit : realizes k x) :
    x = constant := by
  funext i
  rcases earliest x (i+1) with more | ⟨n, _, stop⟩
  · exact more i (by omega)
  · have bad := seen n (needStates x n k stop fit)
    rw [stop.2] at bad
    contradiction

theorem finiteRun : ¬progress constant := by
  rintro ⟨r, dec⟩
  have h (i : Nat) : r i + i ≤ r 0 := by
    induction i with
    | zero => simp
    | succ i ih =>
      have := dec i rfl
      omega
  have := h (r 0 + 1)
  omega

/-- Exclude every model without witnessing any incorrect prediction. -/
theorem warning (k : Nat) (x : Trace) (seen : moves k x) (side : progress x) :
    ¬realizes k x := by
  intro fit
  rw [locked k x seen fit] at side
  exact finiteRun side

/-- Before k, even a valid progress guarantee permits a fitting world. -/
theorem sharp (h k : Nat) (lt : h < k) :
    ∃ x, moves h x ∧ progress x ∧ realizes k x :=
  ⟨cap h, (capStop h).1, capProgress h, capFits h k lt⟩

-- A decision made from h replies cannot depend on the continuation.
def usesOnly (h : Nat) (alert : Trace → Prop) :=
  ∀ x y, agrees h x y → (alert x ↔ alert y)

theorem noBlindAlarm (k h : Nat) (alert : Trace → Prop) (locality : usesOnly h alert)
    (sound : ∀ x, alert x → ¬realizes k x) (world model : Trace)
    (same : agrees h world model) (fit : realizes k model) : ¬alert world :=
  fun a => sound model ((locality world model same).mp a) fit

/-- For every finite horizon, the very same observations can hide class failure. -/
theorem blindSpot (k h : Nat) (hk : 0 < k) :
    ∃ x y, agrees h x y ∧ realizes k x ∧ ¬realizes k y ∧ progress y := by
  refine ⟨constant, cap (max k h), ?_, constantFits k hk, ?_, capProgress _⟩
  · intro i hi
    exact ((capStop (max k h)).1 i (by omega)).symm
  · rw [exactBudget]
    omega

/-- A warning cannot date the failure from the prefix and progress alone.
    Both admissible worlds support the alarm, but their first stalls differ. -/
theorem undated (h n m : Nat) (hn : h ≤ n) (hm : h ≤ m) :
    agrees h (cap n) (cap m) ∧ progress (cap n) ∧ progress (cap m) ∧
      firstStop n (cap n) ∧ firstStop m (cap m) := by
  refine ⟨?_, capProgress _, capProgress _, capStop _, capStop _⟩
  intro i hi
  exact ((capStop n).1 i (by omega)).trans ((capStop m).1 i (by omega)).symm

/-- An ordered position with a ceiling supplies the missing premise.
    A finite set of positions alone would permit cycling. -/
theorem fromPosition (x : Trace) (position : Nat → Nat) (ceiling : Nat)
    (bound : ∀ i, position i ≤ ceiling)
    (strict : ∀ i, x i = true → position i < position (i+1)) : progress x := by
  refine ⟨fun i => ceiling - position i, ?_⟩
  intro i hi
  have := strict i hi
  have := bound (i+1)
  dsimp
  omega

-- Supplementary LeanDuet comparison only. The deployed theorem 'warning'
-- above does not even take a later observation as an argument.
theorem viaEarly (k : Nat) (x : Trace) (n : Nat)
    (seen : moves k x) (side : progress x) (_later : x n = false) : ¬realizes k x :=
  warning k x seen side

theorem viaLate (k : Nat) (x : Trace) (n : Nat)
    (seen : moves k x) (_side : progress x) (later : x n = false) : ¬realizes k x := by
  intro fit
  rw [locked k x seen fit] at later
  contradiction

end Humility
