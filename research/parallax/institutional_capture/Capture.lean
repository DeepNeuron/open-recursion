import Std

namespace Capture

-- A booked day reduces the cumulative deficit by one. A miss adds one.
-- Paths continue on paper after failure, without restoring eligibility.
abbrev Path := Nat → Int

def Valid (T : Nat) (d : Path) : Prop :=
  d 0 = 0 ∧ d T = 0 ∧ ∀ t < T, d (t+1) = d t + 1 ∨ d (t+1) = d t - 1

def Fails (T b : Nat) (d : Path) : Prop := ∃ t ≤ T, (b : Int) < d t

-- Ticket multiplicity is weight. Zero total daily increment expresses equal
-- ex ante probability of a booking and a miss for this one participant.
def mass (xs : List Path) (t : Nat) := (xs.map fun d => d t).sum
def daily (xs : List Path) (t : Nat) := (xs.map fun d => d (t+1) - d t).sum

def Fair (T : Nat) (xs : List Path) : Prop :=
  xs ≠ [] ∧ (∀ d ∈ xs, Valid T d) ∧ ∀ t < T, daily xs t = 0

theorem ledger (xs : List Path) (t : Nat) :
    mass xs (t+1) = mass xs t + daily xs t := by
  induction xs with
  | nil => simp [mass, daily]
  | cons d ds ih =>
    simp only [mass, daily, List.map_cons, List.sum_cons] at *
    omega

theorem zero_mean {T : Nat} {xs : List Path} (h : Fair T xs)
    (t : Nat) (ht : t ≤ T) : mass xs t = 0 := by
  induction t with
  | zero =>
    have initial : ∀ ds : List Path, (∀ d ∈ ds, Valid T d) → mass ds 0 = 0 := by
      intro ds
      induction ds with
      | nil => simp [mass]
      | cons d ds ih =>
        intro hd
        have hd0 := (hd d (by simp)).1
        have rest := ih (fun e he => hd e (by simp [he]))
        simp [mass] at rest ⊢
        simp [hd0, rest]
    exact initial xs h.2.1
  | succ t ih =>
    rw [ledger, ih (by omega), h.2.2 t ht, Int.add_zero]

theorem speed {T : Nat} {d : Path} (v : Valid T d) (i j : Nat)
    (h : i ≤ j) (hj : j ≤ T) :
    d j - d i ≤ (j : Int) - i ∧ d i - d j ≤ (j : Int) - i := by
  induction j with
  | zero => have : i = 0 := by omega
            subst i
            omega
  | succ j ih =>
    by_cases eq : i = j+1
    · subst i; omega
    · have := ih (by omega) (by omega)
      have step := v.2.2 j hj
      omega

-- From either side of the midpoint, reaching b+1 and returning to zero
-- requires a sufficiently large midpoint deficit.
theorem midpoint {m b : Nat} {d : Path} (v : Valid (2*m) d)
    (h : Fails (2*m) b d) : 2 * ((b : Int)+1) - m ≤ d m := by
  obtain ⟨t, ht, bad⟩ := h
  have start := v.1
  have stop := v.2.1
  have first := speed v 0 t (by omega) ht
  have last := speed v t (2*m) ht (by omega)
  by_cases earlier : t ≤ m
  · have := speed v t m earlier (by omega)
    omega
  · have := speed v m t (by omega) ht
    omega

theorem positive_mass (xs : List Path) (m : Nat) (hne : xs ≠ [])
    (hp : ∀ d ∈ xs, 0 < d m) : 0 < mass xs m := by
  induction xs with
  | nil => contradiction
  | cons d ds ih =>
    have hd := hp d (by simp)
    have rest : 0 ≤ mass ds m := by
      by_cases e : ds = []
      · simp [e, mass]
      · exact Int.le_of_lt (ih e (fun a ha => hp a (by simp [ha])))
    change 0 < d m + mass ds m
    omega

theorem necessary {m b : Nat} {xs : List Path} (fair : Fair (2*m) xs)
    (allBad : ∀ d ∈ xs, Fails (2*m) b d) : 4*(b+1) ≤ 2*m := by
  apply Classical.byContradiction
  intro h
  have pos := positive_mass xs m fair.1 (by
    intro d hd
    have := midpoint (fair.2.1 d hd) (allBad d hd)
    omega)
  have := zero_mean fair m (by omega)
  omega

def opposite (d : Path) : Path := fun t => -d t

theorem fair_pair {T : Nat} {d : Path} (v : Valid T d) :
    Fair T [d, opposite d] := by
  refine ⟨by simp, ?_, ?_⟩
  · intro e he
    simp only [List.mem_cons, List.not_mem_nil, or_false] at he
    rcases he with rfl | rfl
    · exact v
    · refine ⟨by simp [opposite, v.1], by simp [opposite, v.2.1], ?_⟩
      intro t ht
      have := v.2.2 t ht
      unfold opposite
      omega
  · intro t _
    simp [daily, opposite]
    <;> omega

def wave (k t : Nat) : Int :=
  if t ≤ k then t else if t ≤ 3*k then 2*(k : Int) - t else (t : Int) - 4*k

theorem valid_wave (k : Nat) : Valid (4*k) (wave k) := by
  refine ⟨by simp [wave], ?_, ?_⟩
  · unfold wave
    repeat' first | omega | split
  · intro t ht
    unfold wave
    repeat' first | omega | split

theorem sharp (b : Nat) :
    ∃ xs, Fair (4*(b+1)) xs ∧ ∀ d ∈ xs, Fails (4*(b+1)) b d := by
  refine ⟨_, fair_pair (valid_wave (b+1)), ?_⟩
  intro d hd
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hd
  rcases hd with rfl | rfl
  · refine ⟨b+1, by omega, ?_⟩
    simp [wave]; omega
  · refine ⟨3*(b+1), by omega, ?_⟩
    simp only [opposite, wave]
    repeat' first | omega | split

def alternate (t : Nat) : Int := (t % 2 : Nat)

theorem safe_pair (b : Nat) (hb : 1 ≤ b) (k : Nat) :
    Fair (4*k) [alternate, opposite alternate] ∧
    ∀ d ∈ [alternate, opposite alternate], ¬ Fails (4*k) b d := by
  constructor
  · apply fair_pair
    refine ⟨rfl, ?_, ?_⟩
    · unfold alternate; omega
    · intro t _
      unfold alternate
      omega
  · intro d hd bad
    obtain ⟨t, _, ht⟩ := bad
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hd
    rcases hd with rfl | rfl <;> simp only [opposite, alternate] at ht <;> omega

#print axioms necessary
#print axioms sharp
#print axioms safe_pair
end Capture

namespace Capture

-- A ticket is a pair of independent orientation coins. For a fixed day,
-- switching the allocation pattern just permutes these four tickets.
abbrev Ticket := Bool × Bool

def snapshot (a b : Bool) (p : Ticket) : Bool × Bool × Bool × Bool :=
  let x := a != p.1
  let y := b != p.2
  (x, !x, y, !y)

def relabel (a b : Bool) (p : Ticket) : Ticket :=
  (p.1 != (a != b), p.2 != (a != b))

theorem same_day (a b : Bool) (p : Ticket) :
    snapshot a b p = snapshot b a (relabel a b p) ∧
    relabel a b (relabel a b p) = p := by
  obtain ⟨x, y⟩ := p
  cases a <;> cases b <;> cases x <;> cases y <;> decide

-- Stronger fairness assumption: equal full path distributions, represented
-- as two lists with the same multiplicities. Targeted sure failure of only
-- one participant is then impossible.
theorem full_path_control {T b : Nat} {xs ys : List Path} (same : xs.Perm ys)
    (bad : ∀ d ∈ xs, Fails T b d) : ∀ d ∈ ys, Fails T b d :=
  fun d hd => bad d (same.mem_iff.mpr hd)

#print axioms same_day
#print axioms full_path_control
end Capture
