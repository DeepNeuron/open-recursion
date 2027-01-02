import Init

/-! Two portable lesson repertoires and a public, disturbed offer protocol.
    A stop ends the interaction. Continued growth is conditional on assent. -/
namespace Coevolution

/-- A skill is also a lesson the holder can deliver without the partner. -/
def knows (n k : Nat) : Prop := k ≤ n

/-- A learner needs a demonstration at its own frontier to advance. -/
def learn (n teacher : Nat) : Nat := if n ≤ teacher then n + 1 else n

theorem reciprocal_iff (a b : Nat) :
    a < learn a b ∧ b < learn b a ↔ a = b := by
  unfold learn
  split <;> split <;> omega

/-- Old skills survive, a fresh lesson becomes teachable, and removing
    that lesson alone blocks precisely the following advance. -/
theorem feedback (n : Nat) :
    (∀ k, knows n k → knows (learn n n) k) ∧
    (knows (learn n n) (n+1) ∧ ¬ knows n (n+1)) ∧
    learn (n+1) (learn n n) = n+2 ∧ learn (n+1) n = n+1 := by
  simp [knows, learn]
  omega

/-- Both must be able to retain *their own* repertoire on the same exit.
    Input order is mode, offer, disturbance, votes A and B, stocks A and B. -/
structure Protocol (M : Type) where
  exit : M → Bool → Bool → Bool → Bool → Nat → Nat → Nat × Nat
  works : M → Bool → Prop
  next : M → Bool → Bool → M

variable {M : Type} (p : Protocol M)

def Safe (m : M) : Prop :=
  ∀ o d a b x y, a = false ∨ b = false → p.exit m o d a b x y = (x, y)

/-- False removes only the terminal exit check for the ablation. -/
def horizon (terminal : Bool) : Nat → M → Prop
  | 0, m => if terminal then Safe p m else True
  | n+1, m => Safe p m ∧ ∃ o, p.works m o ∧ ∀ d, horizon terminal n (p.next m o d)

abbrev K := horizon p true

theorem shorten (t : Bool) (n : Nat) (m : M) :
    horizon p t (n+1) m → horizon p t n m := by
  induction n generalizing m with
  | zero =>
    intro h
    cases t
    · exact True.intro
    · exact h.1
  | succ n ih =>
    rintro ⟨s, o, w, h⟩
    exact ⟨s, o, w, fun d => ih _ (h d)⟩

/-- Follow a fixed offer policy through a list of disturbances, in order. -/
def follow (f : M → Bool) (m : M) : List Bool → M
  | [] => m
  | d :: ds => follow f (p.next m (f m) d) ds

def Perpetual (f : M → Bool) (m : M) : Prop :=
  ∀ ds, let q := follow p f m ds
        Safe p q ∧ p.works q (f q)

theorem necessary {f : M → Bool} {m : M} (h : Perpetual p f m) (n : Nat) :
    K p n m := by
  induction n generalizing m with
  | zero => exact (h []).1
  | succ n ih =>
    exact ⟨(h []).1, f m, (h []).2, fun d => ih (fun ds => h (d :: ds))⟩

/-- Once elimination stabilizes, one offer per public mode suffices for
    every history. Binary offers permit a direct selector. -/
theorem extractPolicy (n : Nat) (closed : ∀ q, K p n q → K p (n+1) q) :
    ∃ f, ∀ m, K p n m → Perpetual p f m := by
  classical
  let good := fun q o => p.works q o ∧ ∀ d, K p n (p.next q o d)
  let f := fun q => if good q false then false else true
  have choose : ∀ q, K p n q → good q (f q) := by
    intro q h
    unfold f
    split
    · assumption
    · obtain ⟨o, ho⟩ := (closed q h).2
      cases o with
      | true => exact ho
      | false => contradiction
  refine ⟨f, ?_⟩
  intro m hm ds
  induction ds generalizing m with
  | nil => exact ⟨(closed m hm).1, (choose m hm).1⟩
  | cons d ds ih => exact ih _ ((choose m hm).2 d)

/-- A mode lost in elimination round n+1 requires at least n+1 distinct
    eliminated modes. Remove that mode from the cover and recurse. -/
theorem loss_bound (t : Bool) (n : Nat) (m : M) (h : horizon p t n m)
    (bad : ¬ horizon p t (n+1) m) (modes : List M)
    (cover : ∀ q, ¬ horizon p t (n+1) q → q ∈ modes) : n < modes.length := by
  classical
  induction n generalizing m modes with
  | zero => exact List.length_pos_of_mem (cover m bad)
  | succ n ih =>
    have mem := cover m bad
    obtain ⟨s, o, w, step⟩ := h
    have missed : ∃ d, ¬ horizon p t (n+1) (p.next m o d) := by
      apply Classical.byContradiction
      intro no
      exact bad ⟨s, o, w, fun d => Classical.byContradiction (fun x => no ⟨d, x⟩)⟩
    obtain ⟨d, fail⟩ := missed
    have smaller : n < (modes.erase m).length := by
      apply ih _ (step d) fail
      intro q nq
      have ne : q ≠ m := by
        rintro rfl
        exact nq ⟨s, o, w, step⟩
      exact (List.mem_erase_of_ne ne).mpr (cover q (fun x => nq (shorten p t _ q x)))
    rw [List.length_erase_of_mem mem] at smaller
    omega

theorem stable (t : Bool) (modes : List M) (all : ∀ m, m ∈ modes) (m : M)
    (h : horizon p t modes.length m) : horizon p t (modes.length+1) m := by
  apply Classical.byContradiction
  exact fun bad => (Nat.lt_irrefl _) (loss_bound p t _ m h bad modes (fun q _ => all q))

/-- At the mode bound even the weaker test checks the last exit implicitly. -/
theorem terminal_recovered (modes : List M) (all : ∀ m, m ∈ modes) (m : M)
    (h : horizon p false modes.length m) : K p modes.length m := by
  have shift : ∀ n q, horizon p false (n+1) q → K p n q := by
    intro n
    induction n with
    | zero => exact fun _ x => x.1
    | succ n ih =>
      rintro _ ⟨s, o, w, step⟩
      exact ⟨s, o, w, fun d => ih _ (step d)⟩
  exact shift _ _ (stable p false modes all m h)

theorem finite_iff (modes : List M) (all : ∀ m, m ∈ modes) (m : M) :
    K p modes.length m ↔ ∃ f, Perpetual p f m := by
  obtain ⟨f, hf⟩ := extractPolicy p modes.length (stable p true modes all)
  exact ⟨fun h => ⟨f, hf m h⟩, fun ⟨_, h⟩ => necessary p h modes.length⟩

/-- Run accepted offers from arbitrary initial levels. A broken exchange
    contributes nothing, even if it changes the public mode. -/
noncomputable def run (f : M → Bool) (m : M) (a b : Nat) : List Bool → Nat × Nat :=
  open Classical in
  fun ds => match ds with
    | [] => (a, b)
    | d :: tail =>
      let q := p.next m (f m) d
      if p.works m (f m) then run f q (learn a b) (learn b a) tail
      else run f q a b tail

theorem growth {m : M} {f : M → Bool} (h : Perpetual p f m) (ds : List Bool)
    (n : Nat) : run p f m n n ds = (n + ds.length, n + ds.length) := by
  induction ds generalizing m n with
  | nil => simp [run]
  | cons d ds ih =>
    have hw : p.works m (f m) := (h []).2
    have hn : Perpetual p f (p.next m (f m) d) := fun tail => h (d :: tail)
    rw [run]
    simp only [hw, if_true, ih hn, learn, Nat.le_refl, List.length_cons]
    simp [Nat.add_assoc, Nat.add_comm, Nat.add_left_comm]

/-- One common policy witnesses growth on every accepted history and a
    stock-preserving exit at every prefix, including the empty history. -/
theorem coevolution (modes : List M) (all : ∀ m, m ∈ modes) (m : M)
    (h : K p modes.length m) :
    ∃ f, ∀ ds, Safe p (follow p f m ds) ∧
      ∀ n, run p f m n n ds = (n + ds.length, n + ds.length) := by
  obtain ⟨f, hf⟩ := (finite_iff p modes all m).mp h
  exact ⟨f, fun ds => ⟨(hf ds).1, growth p hf ds⟩⟩

/-- The converse uses observed stocks. A single missed exchange cannot
    be made up later because the rate is at most one level per round. -/
theorem realized {m : M} {f : M → Bool} (n : Nat)
    (h : ∀ ds, Safe p (follow p f m ds) ∧
      run p f m n n ds = (n + ds.length, n + ds.length)) : Perpetual p f m := by
  intro ds
  induction ds generalizing m n with
  | nil =>
    refine ⟨(h []).1, ?_⟩
    change p.works m (f m)
    apply Classical.byContradiction
    intro fail
    have eq := (h [false]).2
    simp [run, fail] at eq
  | cons d ds ih =>
    have hw : p.works m (f m) := by
      apply Classical.byContradiction
      intro fail
      have eq := (h [d]).2
      simp [run, fail] at eq
    apply ih (m := p.next m (f m) d) (n := n + 1)
    intro tail
    refine ⟨(h (d :: tail)).1, ?_⟩
    have eq := (h (d :: tail)).2
    rw [run] at eq
    simpa [hw, learn, Nat.add_assoc, Nat.add_comm, Nat.add_left_comm] using eq

theorem exact_test (modes : List M) (all : ∀ m, m ∈ modes) (m : M) (n : Nat) :
    K p modes.length m ↔ ∃ f, ∀ ds, Safe p (follow p f m ds) ∧
      run p f m n n ds = (n + ds.length, n + ds.length) := by
  constructor
  · intro h
    obtain ⟨f, hf⟩ := coevolution p modes all m h
    exact ⟨f, fun ds => ⟨(hf ds).1, (hf ds).2 n⟩⟩
  · rintro ⟨f, hf⟩
    exact necessary p (realized p n hf) modes.length

theorem two_iff (b : Protocol Bool) (m : Bool) :
    K b 2 m ↔ ∃ f, Perpetual b f m :=
  finite_iff b [false, true] (by intro q; cases q <;> simp) m

/-- An observed change of mode can require a different next offer. -/
def school : Protocol Bool where
  exit := fun _ _ _ _ _ x y => (x, y)
  works := fun m o => o = m
  next := fun _ _ d => d

theorem possible (m : Bool) : K school 2 m :=
  ⟨fun _ _ _ _ _ _ _ => rfl, m, rfl, fun d =>
    ⟨fun _ _ _ _ _ _ _ => rfl, d, rfl, fun _ _ _ _ _ _ _ _ => rfl⟩⟩

/-- Both modes have exits. The second mode has no working exchange. -/
def trap : Protocol Bool := { school with
  works := fun m _ => m = false
  next := fun _ _ _ => true }

theorem one_round_trap : K trap 1 false ∧ ¬ K trap 2 false := by
  constructor
  · exact ⟨fun _ _ _ _ _ _ _ => rfl, false, rfl, fun _ _ _ _ _ _ _ _ => rfl⟩
  · rintro ⟨_, _, _, h⟩
    obtain ⟨_, _, impossible, _⟩ := h false
    cases impossible

/-- One shared backup. Each lone refusal passes, but both cannot exit. -/
def shared : Protocol Bool := { school with
  exit := fun _ _ _ a b x y => (x, if a || b then y else 0) }

theorem simultaneous :
    (∀ m o d a b x y, a ≠ b → shared.exit m o d a b x y = (x, y)) ∧
    (∀ m, ¬ Safe shared m) := by
  constructor
  · intro m o d a b x y h
    cases a <;> cases b <;> first | rfl | contradiction
  · intro m h
    have bad := h false false false false 1 1 (.inl rfl)
    cases bad

/-- Tightness. With N+1 public modes a counter starting at N can
    sustain N exchanges and then stop, even though exits always work. -/
def countdown (N : Nat) : Protocol (Fin (N+1)) where
  exit := fun _ _ _ _ _ x y => (x, y)
  works := fun m _ => 0 < m.val
  next := fun m _ _ => ⟨m.val - 1, by omega⟩

theorem remaining (N k : Nat) (m : Fin (N+1)) : K (countdown N) k m ↔ k ≤ m.val := by
  induction k generalizing m with
  | zero => exact ⟨fun _ => Nat.zero_le _, fun _ _ _ _ _ _ _ _ => rfl⟩
  | succ k ih =>
    constructor
    · rintro ⟨_, o, w, h⟩
      have le := (ih _).mp (h false)
      change k ≤ m.val - 1 at le
      change 0 < m.val at w
      omega
    · intro le
      refine ⟨fun _ _ _ _ _ _ _ => rfl, false, ?_, fun d => (ih _).mpr ?_⟩
      · change 0 < m.val
        omega
      · change k ≤ m.val - 1
        omega

theorem sharp (N : Nat) :
    ∃ m, K (countdown N) N m ∧ ¬ K (countdown N) (N+1) m := by
  let m : Fin (N+1) := ⟨N, Nat.lt_succ_self _⟩
  exact ⟨m, (remaining N N m).mpr (Nat.le_refl _),
    fun h => (Nat.lt_irrefl N) ((remaining N (N+1) m).mp h)⟩

/-- A rival mechanism ignores the teacher. Both laws agree on *all*
    synchronized inputs. Only the first needs the new partner lesson. -/
def solo (n _teacher : Nat) : Nat := n + 1

theorem attribution :
    (∀ n, learn n n = solo n n) ∧ (∀ n, learn (n+1) n ≠ solo (n+1) n) := by
  simp [learn, solo]

end Coevolution

open Coevolution
#print axioms reciprocal_iff
#print axioms feedback
#print axioms stable
#print axioms terminal_recovered
#print axioms two_iff
#print axioms coevolution
#print axioms exact_test
#print axioms possible
#print axioms one_round_trap
#print axioms simultaneous
#print axioms sharp
#print axioms attribution
