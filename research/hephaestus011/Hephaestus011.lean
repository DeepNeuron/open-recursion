import Std

/-!
HEPHAESTUS-011 · The Geometry of Causal Memory
Synthetic exploratory model, 2026-12-31. GPT-6 (Codex) for Deep Prasad.
Lean 4.19.0, Std only. Run with lean -DwarningAsError=true Hephaestus011.lean.

A current, arbitrary Boolean answer lives on one of n channels. Every other
channel returns false. A prior history can encode the channel in one of m
labels. It cannot encode today's answer. A closed loop can change the
label while restoring the visible controls. These are model assumptions,
not claims about babies, genes, or the origin of a learning rule.
-/
namespace CausalMemory

-- A finite, deterministic, adaptive experiment with exact binary probes.
inductive Plan where
  | done (answer : Bool)
  | ask (channel : Nat) (no yes : Plan)

def run (j : Nat) (answer : Bool) : Plan → Bool
  | .done b => b
  | .ask i no yes => if (i == j && answer) then run j answer yes else run j answer no

def depth : Plan → Nat
  | .done _ => 0
  | .ask _ no yes => 1 + max (depth no) (depth yes)

def quiet : Plan → List Nat
  | .done _ => []
  | .ask i no _ => i :: quiet no

theorem quiet_le (p : Plan) : (quiet p).length ≤ depth p := by
  induction p with
  | done => simp [quiet, depth]
  | ask i no yes h _ =>
    simp only [quiet, depth, List.length_cons]
    omega

theorem omitted (p : Plan) (j : Nat) (h : j ∉ quiet p) :
    run j true p = run j false p := by
  induction p with
  | done => rfl
  | ask i no yes ih _ =>
    simp only [quiet, List.mem_cons, not_or] at h
    simpa [run, Ne.symm h.1] using ih h.2

theorem necessary (p : Plan) (j : Nat) (ok : ∀ b, run j b p = b) :
    j ∈ quiet p := by
  by_cases h : j ∈ quiet p
  · exact h
  · have e := omitted p j h
    rw [ok, ok] at e
    contradiction

private theorem subset_length (xs ys : List Nat) (nd : xs.Nodup)
    (h : ∀ a ∈ xs, a ∈ ys) : xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hx, rest⟩ := List.nodup_cons.mp nd
    have a := h x (by simp)
    have b := ih (ys.erase x) rest (by
      intro y hy
      have ne : y ≠ x := by intro e; subst y; exact hx hy
      exact (List.mem_erase_of_ne ne).mpr (h y (by simp [hy])))
    rw [List.length_erase_of_mem a] at b
    have pos := List.length_pos_of_mem a
    simp only [List.length_cons]
    omega

private theorem budget (labels : List Nat) (policy : Nat → Plan) (k : Nat)
    (cap : ∀ s ∈ labels, depth (policy s) ≤ k) :
    (labels.flatMap (fun s => quiet (policy s))).length ≤ labels.length * k := by
  induction labels with
  | nil => simp
  | cons s ss ih =>
    have a := Nat.le_trans (quiet_le (policy s)) (cap s (by simp))
    have b := ih (by intro r hr; exact cap r (by simp [hr]))
    rw [List.flatMap_cons, List.length_append, List.length_cons, Nat.succ_mul]
    omega

-- All adaptive policies. Having m internal labels and k subsequent
-- probes can cover at most m*k possible locations.
theorem lower (n m k : Nat) (encode : Nat → Nat) (policy : Nat → Plan)
    (range_ok : ∀ j < n, encode j < m)
    (cap : ∀ s < m, depth (policy s) ≤ k)
    (ok : ∀ j < n, ∀ b, run j b (policy (encode j)) = b) :
    n ≤ m*k := by
  let labels := List.range m
  have b := budget labels policy k (by
    intro s hs
    exact cap s (List.mem_range.mp hs))
  have a := subset_length (List.range n)
      (labels.flatMap (fun s => quiet (policy s))) List.nodup_range (by
    intro j hj
    have hj' := List.mem_range.mp hj
    exact List.mem_flatMap.mpr ⟨encode j, List.mem_range.mpr (range_ok j hj'),
      necessary _ j (ok j hj')⟩)
  simpa [labels] using Nat.le_trans a b

def scan : List Nat → Plan
  | [] => .done false
  | x :: xs => .ask x (scan xs) (.done true)

theorem scan_depth (xs : List Nat) : depth (scan xs) = xs.length := by
  induction xs <;> simp_all [scan, depth, Nat.add_comm]

theorem scan_ok (xs : List Nat) (j : Nat) (b : Bool) (h : j ∈ xs) :
    run j b (scan xs) = b := by
  have zero : ∀ zs, run j false (scan zs) = false := by
    intro zs
    induction zs <;> simp_all [scan, run]
  cases b with
  | false => exact zero xs
  | true =>
    induction xs with
    | nil => contradiction
    | cons i is ih =>
      by_cases e : i = j
      · simp [scan, run, e]
      · have hi := (List.mem_cons.mp h).resolve_left (Ne.symm e)
        simp [scan, run, e, ih hi]

-- Padding the final bucket is legal. Out-of-range probes are silent.
def bucket (m k s : Nat) := (List.range k).map (fun t => m*t+s)

theorem upper (n m k : Nat) (hm : 0 < m) (capacity : n ≤ m*k) :
    (∀ j < n, j%m < m) ∧
    (∀ s, depth (scan (bucket m k s)) = k) ∧
    (∀ j < n, ∀ b, run j b (scan (bucket m k (j%m))) = b) := by
  refine ⟨fun j _ => Nat.mod_lt _ hm, ?_, ?_⟩
  · intro s
    simp [scan_depth, bucket]
  · intro j hj b
    have lt : j / m < k := (Nat.div_lt_iff_lt_mul hm).mpr (by
      rw [Nat.mul_comm]; exact Nat.lt_of_lt_of_le hj capacity)
    exact scan_ok _ _ _ (List.mem_map.mpr ⟨j/m, List.mem_range.mpr lt, Nat.div_add_mod j m⟩)

-- The same current state and visible controls can be reached by initialization
-- or experience. The observer sees the controls, not the private code.
structure State where
  gate : Bool
  load : Bool
  code : Nat
  deriving DecidableEq, Repr

def home (s : Nat) : State := ⟨false, false, s⟩
def view (s : State) := (s.gate, s.load)
def A (s : State) := { s with gate := !s.gate }
def B (cue : Nat) (s : State) :=
  { s with load := !s.load, code := if s.gate then s.code ^^^ cue else s.code }

def loop (cue : Nat) (s : State) := B cue (A (B cue (A s)))
def grouped (cue : Nat) (s : State) := B cue (B cue (A (A s)))

theorem reversible (cue : Nat) (s : State) :
    A (A s) = s ∧ B cue (B cue s) = s := by
  rcases s with ⟨g,l,c⟩
  cases g <;> simp [A, B, Nat.xor_assoc]

theorem holonomy (cue s : Nat) :
    loop cue (home s) = home (s ^^^ cue) ∧
    grouped cue (home s) = home s ∧
    view (loop cue (home s)) = view (grouped cue (home s)) := by
  simp [loop, grouped, home, A, B, view]

theorem return_twice (cue s : Nat) :
    loop cue (loop cue (home s)) = home s := by
  rw [(holonomy _ _).1, (holonomy _ _).1]
  simp [Nat.xor_assoc]

theorem origin_limit (cue : Nat) (future : State → α) :
    future (loop cue (home 0)) = future (home cue) := by
  rw [(holonomy _ _).1, Nat.zero_xor]

-- A common future intervention detects different internal codes,
-- even though both controls have returned to the same visible state.
def test (challenge : Nat) (s : State) := s.code == challenge

theorem return_of_memory (cue : Nat) (h : cue ≠ 0) :
    test cue (loop cue (home 0)) ≠ test cue (grouped cue (home 0)) := by
  rw [(holonomy _ _).1, (holonomy _ _).2.1]
  simp [test, home, h, Ne.symm h]

-- End-to-end: the closed path registers j mod m. Today's answer can
-- change arbitrarily after the path. It must still be probed.
theorem rediscover (n m k : Nat) (hm : 0 < m) (hc : n ≤ m*k)
    (j : Nat) (hj : j < n) (today : Bool) :
    run j today (scan (bucket m k (loop (j%m) (home 0)).code)) = today := by
  rw [(holonomy _ _).1, Nat.zero_xor]
  exact (upper n m k hm hc).2.2 j hj today

theorem stale : run 1 true (scan (bucket 4 2 0)) = false := by decide

-- If one label remains possible at every location after a change of
-- environment, its policy alone must pay the whole search cost.
theorem unreliable (n : Nat) (p : Plan)
    (ok : ∀ j < n, ∀ b, run j b p = b) : n ≤ depth p := by
  have h := lower n 1 (depth p) (fun _ => 0) (fun _ => p)
    (by intros; exact Nat.zero_lt_one) (by intros; exact Nat.le_refl _) ok
  simpa using h

-- A fixed downstream task can separate the paths without inspecting
-- the hidden code. Channel 5 is active, the new answer is true.
def attempt (s : State) := run 5 true (scan (bucket 4 2 s.code))

theorem behavior :
    attempt (loop 1 (home 0)) = true ∧
    attempt (grouped 1 (home 0)) = false ∧
    attempt (loop 1 (loop 1 (home 0))) = false := by decide

-- No unrestricted finite quiet observation period establishes that a
-- retained state can never act. For any proposed horizon H a release
-- gate can stay silent up to and including H and respond one step later.
def delayed (H t : Nat) (s : State) := if t ≤ H then false else attempt s

theorem arbitrary_delay (H : Nat) :
    (∀ t ≤ H, delayed H t (loop 1 (home 0)) = delayed H t (home 0)) ∧
    delayed H (H+1) (loop 1 (home 0)) ≠ delayed H (H+1) (home 0) := by
  constructor
  · intro t ht
    simp [delayed, ht]
  · have a : attempt (home 0) = false := by decide
    simp [delayed, behavior.1, a]

end CausalMemory

#print axioms CausalMemory.lower
#print axioms CausalMemory.upper
#print axioms CausalMemory.reversible
#print axioms CausalMemory.holonomy
#print axioms CausalMemory.return_twice
#print axioms CausalMemory.origin_limit
#print axioms CausalMemory.return_of_memory
#print axioms CausalMemory.rediscover
#print axioms CausalMemory.stale
#print axioms CausalMemory.unreliable
#print axioms CausalMemory.behavior
#print axioms CausalMemory.arbitrary_delay
