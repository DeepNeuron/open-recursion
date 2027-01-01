import Std

/-!
PARALLAX — The Geometry of Epistemic Genesis

Actions compose in reading order. The learner records words and one bit
at a designated origin. The carrier type and action table are semantic
objects used in proofs. The learner need not be able to inspect either.
-/
namespace Genesis

structure System (X A : Type) where
  step : X → A → X
  undo : A → A
  cancel : ∀ x a, step (step x a) (undo a) = x

variable {X A : Type} (m : System X A)

def run (x : X) (w : List A) := w.foldl m.step x
def back (w : List A) := w.reverse.map m.undo
def Loop (x : X) (w : List A) := run m x w = x

theorem append (x : X) (u v : List A) :
    run m x (u ++ v) = run m (run m x u) v := List.foldl_append

theorem restore (x : X) (u : List A) : run m (run m x u) (back m u) = x := by
  induction u generalizing x with
  | nil => rfl
  | cons a u ih =>
    rw [show back m (a :: u) = back m u ++ [m.undo a] by simp [back], append]
    change m.step (run m (run m (m.step x a) u) (back m u)) (m.undo a) = x
    rw [ih, m.cancel]

theorem injective (w : List A) {x y : X} (h : run m x w = run m y w) : x = y := by
  have e := congrArg (fun z => run m z (back m w)) h
  exact (restore m x w).symm.trans (e.trans (restore m y w))

/-- The only comparison needed for building a map. -/
theorem compare_paths (o : X) (u v : List A) :
    Loop m o (u ++ back m v) ↔ run m o u = run m o v := by
  unfold Loop
  rw [append]
  exact ⟨fun h => injective m (back m v) (h.trans (restore m o v).symm),
         fun h => by rw [h, restore]⟩

/-- Run a test at an unnamed destination, reading only the origin bit. -/
theorem transport (o : X) (u w : List A) :
    Loop m o ((u ++ w) ++ back m u) ↔ Loop m (run m o u) w := by
  rw [compare_paths, append]
  rfl

def Same (x y : X) := ∀ w, Loop m x w ↔ Loop m y w
def Reaches (x : X) := ∀ z, ∃ w, run m x w = z

/-- Any point in a connected system is itself a valid origin. -/
theorem reroot {o : X} (h : Reaches m o) (x : X) : Reaches m x := by
  obtain ⟨u, rfl⟩ := h x
  intro y
  obtain ⟨v, rfl⟩ := h y
  exact ⟨back m u ++ v, by rw [append, restore]⟩

structure Symmetry (x y : X) where
  f : X → X
  sends : f x = y
  one : ∀ p q, f p = f q → p = q
  onto : ∀ q, ∃ p, f p = q
  commutes : ∀ p a, f (m.step p a) = m.step (f p) a

theorem respects {x y : X} (s : Symmetry m x y) (z : X) (w : List A) :
    s.f (run m z w) = run m (s.f z) w := by
  induction w generalizing z with
  | nil => rfl
  | cons a w ih =>
    change s.f (run m (m.step z a) w) = run m (m.step (s.f z) a) w
    rw [ih, s.commutes]

theorem same_iff_symmetry {x y : X} (reach : Reaches m x) :
    Same m x y ↔ Nonempty (Symmetry m x y) := by
  constructor
  · intro same
    let path := fun p => Classical.choose (reach p)
    have get (p) : run m x (path p) = p := Classical.choose_spec (reach p)
    have eq (u v) : run m x u = run m x v ↔ run m y u = run m y v :=
      (compare_paths m x u v).symm.trans ((same _).trans (compare_paths m y u v))
    let f := fun p => run m y (path p)
    have lifted (w) : f (run m x w) = run m y w :=
      (eq _ w).mp (get _)
    refine ⟨⟨f, lifted [], ?_, ?_, ?_⟩⟩
    · intro p q h
      exact (get p).symm.trans (((eq (path p) (path q)).mpr h).trans (get q))
    · intro q
      obtain ⟨w, rfl⟩ := reroot m reach y q
      exact ⟨_, lifted w⟩
    · intro p a
      have h := lifted (path p ++ [a])
      rw [append, append, get] at h
      exact h
  · rintro ⟨s⟩ w
    unfold Loop
    have e := respects m s x w
    rw [s.sends] at e
    exact ⟨fun h => e.symm.trans ((congrArg s.f h).trans s.sends),
      fun h => s.one _ _ (e.trans (h.trans s.sends.symm))⟩

/-- The old sensor returns one constant. Programs may combine bits and
move before evaluating another test. Only 'loop' compares locations. -/
inductive Test (A : Type) where
  | literal : Bool → Test A
  | neg : Test A → Test A
  | both : Test A → Test A → Test A
  | after : List A → Test A → Test A
  | loop : List A → Test A

def holds (x : X) : Test A → Prop
  | .literal b => b = true
  | .neg t => ¬ holds x t
  | .both s t => holds x s ∧ holds x t
  | .after u t => holds (run m x u) t
  | .loop w => Loop m x w

def blind : Test A → Prop
  | .literal _ => True
  | .neg t | .after _ t => blind t
  | .both s t => blind s ∧ blind t
  | .loop _ => False

theorem blind_flat (t : Test A) (h : blind t) (x y : X) :
    holds m x t ↔ holds m y t := by
  induction t generalizing x y with
  | literal => exact Iff.rfl
  | neg t ih => exact not_congr (ih h x y)
  | both s t a b => exact and_congr (a h.1 x y) (b h.2 x y)
  | after u t ih => exact ih h _ _
  | loop => exact False.elim h

/-- All test programs together separate exactly the pairs that a single
synthesized loop can separate. No assumption of finiteness is needed. -/
theorem test_iff (x y : X) :
    (∀ t, holds m x t ↔ holds m y t) ↔ Same m x y := by
  refine ⟨fun h w => h (.loop w), ?_⟩
  intro same t
  induction t generalizing x y with
  | literal => exact Iff.rfl
  | neg t ih => exact not_congr (ih x y same)
  | both s t a b => exact and_congr (a x y same) (b x y same)
  | after u t ih =>
    apply ih
    intro w
    exact (transport m x u w).symm.trans ((same _).trans (transport m y u w))
  | loop w => exact same w


/-- A finite table may use path names instead of world identities.
The certificate checks only origin returns on words built from those paths. -/
structure Certificate (o : X) (I : Type) where
  name : I → List A
  start : I
  next : I → A → I
  root : name start = []
  distinct : ∀ i j, Loop m o (name i ++ back m (name j)) → i = j
  edge : ∀ i a, Loop m o ((name i ++ [a]) ++ back m (name (next i a)))

variable {I : Type} {o : X}

theorem faithful (c : Certificate m o I) (i j : I) :
    run m o (c.name i) = run m o (c.name j) ↔ i = j :=
  ⟨fun h => c.distinct i j ((compare_paths m o _ _).mpr h),
   fun h => by rw [h]⟩

theorem simulate (c : Certificate m o I) (i : I) (w : List A) :
    run m o (c.name (w.foldl c.next i)) = run m (run m o (c.name i)) w := by
  induction w generalizing i with
  | nil => rfl
  | cons a w ih =>
    have e := (compare_paths m o _ _).mp (c.edge i a)
    rw [append] at e
    rw [List.foldl_cons, ih, ← e]
    rfl

theorem exhausts_reachable (c : Certificate m o I) (w : List A) :
    ∃ i, run m o (c.name i) = run m o w := by
  refine ⟨w.foldl c.next c.start, ?_⟩
  rw [simulate, c.root]
  rfl

theorem predicts_all_loops (c : Certificate m o I) (i : I) (w : List A) :
    w.foldl c.next i = i ↔ Loop m (run m o (c.name i)) w := by
  rw [← faithful m c, simulate]
  rfl

/-- A location split by an invented loop forces a split in every code
that can answer all loop questions. -/
theorem necessary_split {C : Type} (code : X → C) (read : C → List A → Prop)
    (exactRead : ∀ x w, read (code x) w ↔ Loop m x w)
    {x y : X} (diff : ¬ Same m x y) : code x ≠ code y := by
  intro e
  apply diff
  intro w
  rw [← exactRead, ← exactRead, e]

/- A second construction. No map, hidden state, size bound or list of
target distinctions is input. Increasing the depth is a semidecision
procedure. A negative answer at one depth does not warrant stopping. -/
def words (buttons : List A) : Nat → List (List A)
  | 0 => [[]]
  | n + 1 => [] :: buttons.flatMap (fun a => (words buttons n).map (a :: ·))

def search (ask : List A → Bool) (inv : A → A) (buttons : List A) (n : Nat) :=
  let ws := words buttons n
  (ws.flatMap fun w => ws.map fun u => (w, u)).find? fun pair =>
    let (w, u) := pair
    ask w != ask ((u ++ w) ++ u.reverse.map inv)

theorem listed {buttons : List A} (all : ∀ a, a ∈ buttons)
    (w : List A) (n : Nat) (h : w.length ≤ n) : w ∈ words buttons n := by
  induction n generalizing w with
  | zero =>
    have : w = [] := List.eq_nil_of_length_eq_zero (by omega)
    simp [this, words]
  | succ n ih =>
    cases w with
    | nil => simp [words]
    | cons a tail =>
      apply List.mem_cons_of_mem
      exact List.mem_flatMap.mpr ⟨a, all a, List.mem_map.mpr
        ⟨tail, ih tail (by simp at h; omega), rfl⟩⟩

variable {ask : List A → Bool} {buttons : List A}

theorem oracle_iff (ok : ∀ v, ask v = true ↔ Loop m o v) (u w : List A) :
    ask w = ask ((u ++ w) ++ back m u) ↔ (Loop m o w ↔ Loop m (run m o u) w) := by
  rw [← transport, ← ok, ← ok]
  exact Bool.eq_iff_iff

theorem search_sound (ok : ∀ v, ask v = true ↔ Loop m o v) {n : Nat} {u w : List A}
    (found : search ask m.undo buttons n = some (w, u)) :
    ¬ (Loop m o w ↔ Loop m (run m o u) w) := by
  rw [← oracle_iff m ok]
  unfold search at found
  have hit := List.find?_some found
  exact bne_iff_ne.mp hit

/-- Every testable split from the origin will eventually be witnessed
by some finite search depth, even on an infinite orbit. -/
theorem search_complete (ok : ∀ v, ask v = true ↔ Loop m o v)
    (all : ∀ a, a ∈ buttons) (u : List A) (diff : ¬ Same m o (run m o u)) :
    ∃ n, search ask m.undo buttons n ≠ none := by
  classical
  obtain ⟨w, hw⟩ := Classical.not_forall.mp diff
  let n := max w.length u.length
  refine ⟨n, ?_⟩
  intro miss
  have member : (w, u) ∈ ((words buttons n).flatMap fun v =>
      (words buttons n).map fun t => (v, t)) :=
    List.mem_flatMap.mpr ⟨w, listed all w n (Nat.le_max_left _ _),
      List.mem_map.mpr ⟨u, listed all u n (Nat.le_max_right _ _), rfl⟩⟩
  apply List.find?_eq_none.mp miss (w, u) member
  exact bne_iff_ne.mpr (fun eq => hw ((oracle_iff m ok u w).mp eq))

namespace Example

inductive Button where | a | b | rev deriving DecidableEq
open Button

def six (a b c d e f : Fin 6) (i : Fin 6) : Fin 6 :=
  [a,b,c,d,e,f].get i

def move (i : Fin 6) : Button → Fin 6
  | a => six 1 0 3 2 5 4 i
  | b => six 2 4 1 5 3 0 i
  | rev => six 5 2 0 4 1 3 i

def undo : Button → Button
  | a => a
  | b => rev
  | rev => b

def world : System (Fin 6) Button where
  step := move
  undo := undo
  cancel := by intro i z; cases z <;> revert i <;> decide

def shift : Button → Fin 6
  | a => 3
  | b => 1
  | rev => 5

def ring : System (Fin 6) Button where
  step := fun i z => i + shift z
  undo := undo
  cancel := by intro i z; cases z <;> revert i <;> decide

theorem ring_uniform (x y : Fin 6) : Same ring x y := by
  have translation (w : List Button) (i : Fin 6) :
      run ring i w = i + run ring 0 w := by
    induction w generalizing i with
    | nil => simp [run]
    | cons z w ih =>
      change run ring (i + shift z) w = i + run ring (0 + shift z) w
      rw [ih (i + shift z), ih (0 + shift z)]
      rw [Fin.zero_add]
      omega
  intro w
  unfold Loop
  rw [translation w x, translation w y]
  generalize run ring 0 w = k
  revert x y k
  decide

theorem short_agreement (w : List Button) (h : w.length ≤ 2) (i j : Fin 6) :
    Loop world i w ↔ Loop ring j w := by
  unfold Loop
  match w with
  | [] => exact ⟨fun _ => rfl, fun _ => rfl⟩
  | [u] => clear h; cases u <;> revert i j <;> decide
  | [u,v] => clear h; cases u <;> cases v <;> revert i j <;> decide
  | _ :: _ :: _ :: _ => simp at h

theorem third_move : ¬ Loop world 0 [a,b,b] ∧ Loop world 1 [a,b,b] := by
  unfold Loop
  decide

/-- Dropping reversibility breaks the inference. One irreversible button
saturates after one or two steps. Neither system ever returns to zero
after a positive number of presses. Only one has stabilized after one. -/
def cap (limit start count : Nat) := min limit (start + count)

theorem irreversible (n : Nat) :
    (cap 1 0 n = 0 ↔ cap 2 0 n = 0) ∧
    cap 1 (cap 1 0 1) 1 = cap 1 0 1 ∧ cap 2 (cap 2 0 1) 1 ≠ cap 2 0 1 := by
  unfold cap
  omega

def bit (w : List Button) := decide (run world 0 w = 0)

theorem bit_correct (w : List Button) : bit w = true ↔ Loop world 0 w := by
  simp [bit, Loop]

set_option maxHeartbeats 1000000 in
theorem synthesized : search bit undo [a,b,rev] 3 = some ([a,b,b], [a]) := by
  decide

/-- False confidence from a coarse comparator. Move both systems in
lockstep. A sensor comparing only the ring coordinate sees a genuine
ring transcript on every possible word, even at different origins. -/
def paired : System (Fin 6 × Fin 6) Button where
  step := fun x z => (ring.step x.1 z, world.step x.2 z)
  undo := undo
  cancel := by
    intro x z
    exact Prod.ext (ring.cancel x.1 z) (world.cancel x.2 z)

theorem projected (x : Fin 6 × Fin 6) (w : List Button) :
    (run paired x w).1 = run ring x.1 w := by
  induction w generalizing x with
  | nil => rfl
  | cons z w ih => exact ih (paired.step x z)

theorem coarse_transcript (x : Fin 6 × Fin 6) (w : List Button) :
    (run paired x w).1 = x.1 ↔ Loop ring 0 w := by
  rw [projected]
  exact ring_uniform _ _ w

theorem missed_contrast :
    ¬ Loop paired (0,0) [a,b,b,b] ∧
      Loop paired (run paired (0,0) [b]) [a,b,b,b] := by
  unfold Loop
  decide

end Example
end Genesis

#print axioms Genesis.append
#print axioms Genesis.restore
#print axioms Genesis.injective
#print axioms Genesis.compare_paths
#print axioms Genesis.transport
#print axioms Genesis.reroot
#print axioms Genesis.respects
#print axioms Genesis.same_iff_symmetry
#print axioms Genesis.blind_flat
#print axioms Genesis.test_iff
#print axioms Genesis.faithful
#print axioms Genesis.simulate
#print axioms Genesis.exhausts_reachable
#print axioms Genesis.predicts_all_loops
#print axioms Genesis.necessary_split
#print axioms Genesis.listed
#print axioms Genesis.oracle_iff
#print axioms Genesis.search_sound
#print axioms Genesis.search_complete
#print axioms Genesis.Example.ring_uniform
#print axioms Genesis.Example.short_agreement
#print axioms Genesis.Example.third_move
#print axioms Genesis.Example.irreversible
#print axioms Genesis.Example.bit_correct
#print axioms Genesis.Example.synthesized
#print axioms Genesis.Example.projected
#print axioms Genesis.Example.coarse_transcript
#print axioms Genesis.Example.missed_contrast
