import Std

/-!
PARALLAX — The Geometry of Epistemic Finitude

A path is stored newest action first, so a :: u takes a after u.
All paths start at a common root. No bound on the type of states is supplied.
Only the reachable component is at issue.
-/
namespace Finitude

structure World (A : Type) where
  State : Type
  root : State
  step : State → A → State

variable {A : Type}

def run (m : World A) : List A → m.State
  | [] => m.root
  | a :: u => m.step (run m u) a

def Small (m : World A) := ∃ xs : List m.State, ∀ u, run m u ∈ xs

structure Panel (A : Type) where
  paths : List (List A)
  root : [] ∈ paths
  parent : ∀ a u, a :: u ∈ paths → u ∈ paths
  same : List A → List A → Prop
  diff : List A → List A → Prop
  recorded : ∀ u v, same u v ∨ diff u v → u ∈ paths ∧ v ∈ paths

def Fits (p : Panel A) (m : World A) :=
  (∀ u v, p.same u v → run m u = run m v) ∧
  (∀ u v, p.diff u v → run m u ≠ run m v)

/-- Equivalence closure with deterministic propagation on recorded edges. -/
inductive Glue (p : Panel A) : List A → List A → Prop where
  | refl (u) : Glue p u u
  | claim {u v} : p.same u v → Glue p u v
  | symm {u v} : Glue p u v → Glue p v u
  | trans {u v w} : Glue p u v → Glue p v w → Glue p u w
  | step {u v a} : Glue p u v → a :: u ∈ p.paths → a :: v ∈ p.paths →
      Glue p (a :: u) (a :: v)

def Consistent (p : Panel A) := ∀ u v, p.diff u v → ¬ Glue p u v

/-- Any equivalent representative can supply the missing transition. -/
def Closed (p : Panel A) :=
  ∀ u ∈ p.paths, ∀ a, ∃ v, Glue p u v ∧ a :: v ∈ p.paths

variable {p : Panel A} {m : World A} {u v : List A}

theorem sound (h : Fits p m) (g : Glue p u v) : run m u = run m v := by
  induction g with
  | refl => rfl
  | claim e => exact h.1 _ _ e
  | symm _ ih => exact ih.symm
  | trans _ _ i j => exact i.trans j
  | step _ _ _ ih => simp only [run, ih]

theorem consistent (h : Fits p m) : Consistent p :=
  fun i j ne eq => h.2 i j ne (sound h eq)

theorem covered (c : Closed p) (h : Fits p m) (w : List A) :
    ∃ u ∈ p.paths, run m w = run m u := by
  induction w with
  | nil => exact ⟨[],p.root,rfl⟩
  | cons a w ih =>
    obtain ⟨i,hi,e⟩ := ih
    obtain ⟨j,g,hj⟩ := c i hi a
    exact ⟨a :: j,hj,congrArg (fun z => m.step z a) (e.trans (sound h g))⟩

theorem closed_small (c : Closed p) (h : Fits p m) : Small m := by
  refine ⟨p.paths.map (run m), ?_⟩
  intro w
  obtain ⟨i,hi,e⟩ := covered c h w
  exact List.mem_map.mpr ⟨i,hi,e.symm⟩

/- Build two worlds with identical readings on the whole prefix tree.
Use predicates as equivalence classes. The empty class denotes an exit
from the tree. A second coordinate counts steps after this exit. -/
abbrev Label (A : Type) := List A → Prop

def blank : Label A := fun _ => False

def next (p : Panel A) (s : Label A) (a : A) : Label A :=
  fun w => ∃ v, s v ∧ a :: v ∈ p.paths ∧ Glue p (a :: v) w

theorem class_eq : Glue p u = Glue p v ↔ Glue p u v := by
  constructor
  · intro e
    rw [e]
    exact .refl _
  · intro g
    funext w
    exact propext ⟨fun h => g.symm.trans h, fun h => g.trans h⟩

theorem live (p : Panel A) (w : List A) : Glue p w ≠ blank := by
  intro h
  have g : Glue p w w := .refl w
  rw [h] at g
  exact g

theorem next_known {a : A} (hu : a :: u ∈ p.paths) :
    next p (Glue p u) a = Glue p (a :: u) := by
  funext w
  apply propext
  constructor
  · rintro ⟨v,g,hv,e⟩
    exact (Glue.step g hu hv).trans e
  · exact fun e => ⟨u,.refl _,hu,e⟩

theorem next_blank (p : Panel A) (a : A) : next p blank a = blank := by
  funext w
  simp [next, blank]

noncomputable def advance (p : Panel A) (inc : Nat → Nat)
    (s : Label A × Nat) (a : A) : Label A × Nat := by
  classical
  exact if next p s.1 a = blank then (blank, inc s.2) else (next p s.1 a, 0)

noncomputable def build (p : Panel A) (inc : Nat → Nat) : World A where
  State := Label A × Nat
  root := (Glue p [], 0)
  step := advance p inc

theorem replay (inc : Nat → Nat) (hu : u ∈ p.paths) :
    run (build p inc) u = (Glue p u, 0) := by
  induction u with
  | nil => rfl
  | cons a u ih =>
    rw [run, ih (p.parent a u hu)]
    change advance p inc (Glue p u, 0) a = _
    simp [advance, next_known hu, live]

theorem exact_replay (inc : Nat → Nat) (hu : u ∈ p.paths) (hv : v ∈ p.paths) :
    run (build p inc) u = run (build p inc) v ↔ Glue p u v := by
  rw [replay inc hu, replay inc hv]
  exact ⟨fun e => class_eq.mp (congrArg Prod.fst e),
    fun h => congrArg (fun s => (s, (0 : Nat))) (class_eq.mpr h)⟩

theorem model (c : Consistent p) (inc : Nat → Nat) : Fits p (build p inc) := by
  constructor
  · intro i j h
    obtain ⟨hi,hj⟩ := p.recorded i j (.inl h)
    exact (exact_replay inc hi hj).mpr (.claim h)
  · intro i j h eq
    obtain ⟨hi,hj⟩ := p.recorded i j (.inr h)
    exact c i j h ((exact_replay inc hi hj).mp eq)

theorem sink_cases (p : Panel A) (w : List A) :
    run (build p (fun _ => 0)) w = (blank, 0) ∨
    ∃ u ∈ p.paths, run (build p (fun _ => 0)) w = (Glue p u, 0) := by
  induction w with
  | nil => exact .inr ⟨[],p.root,rfl⟩
  | cons a w ih =>
    rw [run]
    rcases ih with e | ⟨i,_,e⟩
    · left
      rw [e]
      change advance p (fun _ => 0) (blank,0) a = _
      simp [advance, next_blank]
    · rw [e]
      by_cases seen : ∃ j, Glue p i j ∧ a :: j ∈ p.paths
      · obtain ⟨j,g,hj⟩ := seen
        refine .inr ⟨a :: j,hj,?_⟩
        rw [class_eq.mpr g]
        change advance p (fun _ => 0) (Glue p j,0) a = _
        simp [advance, next_known hj, live]
      · left
        have empty : next p (Glue p i) a = blank := by
          funext z
          apply propext
          exact ⟨fun ⟨j,g,hj,_⟩ => seen ⟨j,g,hj⟩, False.elim⟩
        change advance p (fun _ => 0) (Glue p i,0) a = _
        simp [advance, empty]

theorem sink_small (p : Panel A) : Small (build p (fun _ => 0)) := by
  refine ⟨(blank,0) :: p.paths.map (fun u => (Glue p u, (0 : Nat))), ?_⟩
  intro w
  rcases sink_cases p w with e | ⟨i,hi,e⟩
  · exact List.mem_cons.mpr (.inl e)
  · exact List.mem_cons.mpr (.inr (List.mem_map.mpr ⟨i,hi,e.symm⟩))

theorem finite_model : Consistent p ↔ ∃ m, Fits p m ∧ Small m :=
  ⟨fun c => ⟨_,model c (fun _ => 0),sink_small p⟩,fun ⟨_,h,_⟩ => consistent h⟩

theorem escape {a : A} (hu : u ∈ p.paths)
    (gap : ¬ ∃ v, Glue p u v ∧ a :: v ∈ p.paths) (n : Nat) :
    ∃ w, run (build p Nat.succ) w = (blank, n+1) := by
  induction n with
  | zero =>
    have empty : next p (Glue p u) a = blank := by
      funext z
      apply propext
      exact ⟨fun ⟨j,g,hj,_⟩ => gap ⟨j,g,hj⟩, False.elim⟩
    refine ⟨a :: u, ?_⟩
    rw [run, replay Nat.succ hu]
    change advance p Nat.succ (Glue p u,0) a = _
    simp [advance, empty]
  | succ n ih =>
    obtain ⟨w,e⟩ := ih
    refine ⟨a :: w, ?_⟩
    rw [run,e]
    change advance p Nat.succ (blank,n+1) a = _
    simp [advance, next_blank]

private theorem bounded (xs : List (Label A × Nat)) :
    ∃ k, ∀ s ∈ xs, s.2 ≤ k := by
  induction xs with
  | nil => exact ⟨0, by simp⟩
  | cons t xs ih =>
    obtain ⟨k,h⟩ := ih
    refine ⟨max t.2 k, ?_⟩
    intro s hs
    rcases List.mem_cons.mp hs with rfl | tail
    · omega
    · have := h s tail
      omega

theorem open_infinite (gap : ¬ Closed p) : ¬ Small (build p Nat.succ) := by
  classical
  obtain ⟨u,miss⟩ := Classical.not_forall.mp gap
  have hu : u ∈ p.paths := Classical.byContradiction fun h => miss (fun e => (h e).elim)
  obtain ⟨a,ha⟩ := Classical.not_forall.mp (fun h => miss (fun _ => h))
  rintro ⟨xs,mem⟩
  obtain ⟨k,bound⟩ := bounded xs
  obtain ⟨w,e⟩ := escape hu ha k
  have inList := mem w
  rw [e] at inList
  exact Nat.not_succ_le_self k (bound _ inList)

/-- Nonvacuous criterion. A hole admits both a finite and an infinite
world that agree on equality of every pair of recorded paths. -/
theorem finitude_iff :
    ((∃ m, Fits p m) ∧ ∀ m, Fits p m → Small m) ↔ Consistent p ∧ Closed p := by
  constructor
  · rintro ⟨⟨_,fits⟩,all⟩
    have c := consistent fits
    exact ⟨c,Classical.byContradiction fun gap =>
      open_infinite gap (all _ (model c Nat.succ))⟩
  · rintro ⟨c,h⟩
    exact ⟨⟨_,model c Nat.succ⟩,fun _ fits => closed_small h fits⟩

/-- A family can index possible sets of faulty sources. Discard
inconsistent branches, require at least one survivor and test all survivors. -/
theorem alternatives_iff {I : Type} (panels : I → Panel A) :
    ((∃ i m, Fits (panels i) m) ∧ ∀ i m, Fits (panels i) m → Small m) ↔
    ((∃ i, Consistent (panels i)) ∧ ∀ i, Consistent (panels i) → Closed (panels i)) := by
  constructor
  · rintro ⟨⟨i,m,h⟩,all⟩
    exact ⟨⟨i,consistent h⟩,fun j c =>
      (finitude_iff.mp ⟨⟨_,model c Nat.succ⟩,all j⟩).2⟩
  · rintro ⟨⟨i,c⟩,all⟩
    exact ⟨⟨i,_,model c Nat.succ⟩,fun j _ h => closed_small (all j (consistent h)) h⟩

/-- No equality evidence beyond tautologies can close a nonempty alphabet. -/
theorem differences_only (a : A) (trivialEq : ∀ i j, p.same i j → i = j) :
    ¬ Closed p := by
  intro c
  have literal {i j} (g : Glue p i j) : i = j := by
    induction g with
    | refl => rfl
    | claim e => exact trivialEq _ _ e
    | symm _ ih => exact ih.symm
    | trans _ _ h k => exact h.trans k
    | step _ _ _ ih => rw [ih]
  have grows (n : Nat) : List.replicate n a ∈ p.paths := by
    induction n with
    | zero => exact p.root
    | succ n h =>
      obtain ⟨v,g,hv⟩ := c _ h a
      rw [List.replicate_succ, literal g]
      exact hv
  have limit (xs : List (List A)) : ∃ k, ∀ w ∈ xs, w.length ≤ k := by
    induction xs with
    | nil => exact ⟨0, by simp⟩
    | cons w xs ih =>
      obtain ⟨k,h⟩ := ih
      refine ⟨max w.length k,?_⟩
      intro v hv
      rcases List.mem_cons.mp hv with rfl | tail
      · omega
      · have := h v tail
        omega
  obtain ⟨k,hk⟩ := limit p.paths
  have := hk _ (grows (k+1))
  simp only [List.length_replicate] at this
  omega

/-- A single unrecorded button leaves an infinite completion available. -/
theorem missing_button (a : A) (untried : ∀ v, a :: v ∉ p.paths) : ¬ Closed p := by
  intro c
  obtain ⟨v,_,hv⟩ := c [] p.root a
  exact untried v hv

/- Active discovery. At depth n try every word of length at most n.
These ideal stages have exact equality readings on that finite set.
The previous theorems also apply to incomplete and fallible reports. -/
def words (buttons : List A) : Nat → List (List A)
  | 0 => [[]]
  | n+1 => [] :: buttons.flatMap (fun a => (words buttons n).map (a :: ·))

variable {buttons : List A}

theorem listed (all : ∀ a, a ∈ buttons) (n : Nat) (w : List A) :
    w ∈ words buttons n ↔ w.length ≤ n := by
  induction n generalizing w with
  | zero => simp [words]
  | succ n ih =>
    cases w with
    | nil => simp [words]
    | cons a w =>
      simp [words, List.mem_flatMap, ih, all, List.mem_map]

def observations (m : World A) (all : ∀ a, a ∈ buttons) (n : Nat) : Panel A where
  paths := words buttons n
  root := (listed all n []).mpr (by simp)
  parent := by
    intro a u hu
    have := (listed all n (a :: u)).mp hu
    exact (listed all n u).mpr (by simp at this; omega)
  same u v := u ∈ words buttons n ∧ v ∈ words buttons n ∧ run m u = run m v
  diff u v := u ∈ words buttons n ∧ v ∈ words buttons n ∧ run m u ≠ run m v
  recorded := fun _ _ h => h.elim (fun e => ⟨e.1,e.2.1⟩) (fun e => ⟨e.1,e.2.1⟩)

theorem observed_fits (m : World A) (all : ∀ a, a ∈ buttons) (n : Nat) :
    Fits (observations m all n) m :=
  ⟨fun _ _ h => h.2.2, fun _ _ h => h.2.2⟩

private theorem short_names (m : World A) (xs : List m.State) :
    ∃ d, ∀ u, run m u ∈ xs → ∃ v : List A, v.length ≤ d ∧ run m u = run m v := by
  induction xs with
  | nil => exact ⟨0, by simp⟩
  | cons s xs ih =>
    obtain ⟨d,h⟩ := ih
    by_cases reachable : ∃ v, run m v = s
    · obtain ⟨v,rfl⟩ := reachable
      refine ⟨max d v.length, ?_⟩
      intro u mem
      rcases List.mem_cons.mp mem with e | tail
      · exact ⟨v,by omega,e⟩
      · obtain ⟨w,hw,eq⟩ := h u tail
        exact ⟨w,by omega,eq⟩
    · exact ⟨d,fun u mem => h u ((List.mem_cons.mp mem).resolve_left
        fun e => reachable ⟨u,e⟩)⟩

/-- Search the depths without a supplied state bound. A finite component
eventually supplies a certificate. An infinite one never does. -/
theorem recognition_iff (m : World A) (all : ∀ a, a ∈ buttons) :
    Small m ↔ ∃ n, Closed (observations m all n) := by
  constructor
  · rintro ⟨xs,cover⟩
    obtain ⟨d,short⟩ := short_names m xs
    refine ⟨d+1,?_⟩
    intro u hu a
    obtain ⟨v,hv,e⟩ := short u (cover u)
    exact ⟨v, .claim ⟨hu,(listed all _ _).mpr (by omega),e⟩,
      (listed all _ _).mpr (by simp; omega)⟩
  · rintro ⟨n,h⟩
    exact closed_small h (observed_fits m all n)

/-- Even a complete, exact, finite-depth survey of an infinite system
fits a finite rival. No finite stage alone can establish infinity. -/
theorem finite_rival (m : World A) (all : ∀ a, a ∈ buttons) (n : Nat) :
    ∃ rival, Fits (observations m all n) rival ∧ Small rival :=
  finite_model.mp (consistent (observed_fits m all n))

namespace TwoSources

/-- Two distinct sources claim a return from the same origin after
two and three repetitions of the only button. At most one can be wrong. -/
def visits (w : World Unit) (n : Nat) := run w (List.replicate n ())

def EitherReturn (w : World Unit) :=
  visits w 2 = w.root ∨ visits w 3 = w.root

theorem three_cover (w : World Unit) (h : EitherReturn w) (u : List Unit) :
    run w u ∈ [w.root, visits w 1, visits w 2] := by
  induction u with
  | nil => exact List.mem_cons_self
  | cons a u ih =>
    cases a
    rw [run]
    simp only [List.mem_cons, List.not_mem_nil, or_false] at ih ⊢
    rcases ih with e | e | e
    · rw [e]; exact .inr (.inl rfl)
    · rw [e]; exact .inr (.inr rfl)
    · rw [e]
      rcases h with two | three
      · rw [two]; exact .inr (.inl rfl)
      · exact .inl three

theorem shared_return (w : World Unit) (h : EitherReturn w) : visits w 6 = w.root := by
  let f := fun x => w.step x ()
  rcases h with two | three
  · change f (f w.root) = w.root at two
    change f (f (f (f (f (f w.root))))) = w.root
    rw [two, two, two]
  · change f (f (f w.root)) = w.root at three
    change f (f (f (f (f (f w.root))))) = w.root
    rw [three, three]

def wheel (period : Nat) : World Unit where
  State := Nat
  root := 0
  step := fun n _ => (n+1) % period

theorem neither_individually_forced :
    EitherReturn (wheel 2) ∧ visits (wheel 2) 3 ≠ (wheel 2).root ∧
    EitherReturn (wheel 3) ∧ visits (wheel 3) 2 ≠ (wheel 3).root := by
  letI : DecidableEq (wheel 2).State := (inferInstance : DecidableEq Nat)
  letI : DecidableEq (wheel 3).State := (inferInstance : DecidableEq Nat)
  unfold EitherReturn
  decide

end TwoSources

namespace Reflections

/-- Two global involutions can generate an infinite reachable component.
Successive false,true pairs walk from 0 to 1 to 2 and so on. -/
def line : World Bool where
  State := Int
  root := 0
  step := fun z b => if b then 1 - z else -z

theorem undo (x : Int) (b : Bool) : line.step (line.step x b) b = x := by
  cases b
  · change - -x = x
    omega
  · change 1 - (1 - x) = x
    omega

theorem walks (n : Nat) : ∃ w, run line w = (n : Int) := by
  induction n with
  | zero => exact ⟨[],rfl⟩
  | succ n ih =>
    obtain ⟨w,e⟩ := ih
    refine ⟨true :: false :: w, ?_⟩
    rw [run,run,e]
    change 1 - -(n : Int) = ((n+1 : Nat) : Int)
    omega

theorem infinite : ¬ Small line := by
  rintro ⟨xs,h⟩
  have bound (ys : List Int) : ∃ k : Nat, ∀ y ∈ ys, y ≤ (k : Int) := by
    induction ys with
    | nil => exact ⟨0, by simp⟩
    | cons z ys ih =>
      obtain ⟨k,hk⟩ := ih
      refine ⟨max z.toNat k, ?_⟩
      intro y mem
      rcases List.mem_cons.mp mem with rfl | e
      · omega
      · have := hk y e
        omega
  obtain ⟨k,hk⟩ := bound xs
  obtain ⟨w,e⟩ := walks (k+1)
  have mem := h w
  rw [e] at mem
  have := hk _ mem
  omega

end Reflections
end Finitude

#print axioms Finitude.sound
#print axioms Finitude.consistent
#print axioms Finitude.covered
#print axioms Finitude.closed_small
#print axioms Finitude.class_eq
#print axioms Finitude.live
#print axioms Finitude.next_known
#print axioms Finitude.next_blank
#print axioms Finitude.replay
#print axioms Finitude.exact_replay
#print axioms Finitude.model
#print axioms Finitude.sink_cases
#print axioms Finitude.sink_small
#print axioms Finitude.finite_model
#print axioms Finitude.escape
#print axioms Finitude.open_infinite
#print axioms Finitude.finitude_iff
#print axioms Finitude.alternatives_iff
#print axioms Finitude.listed
#print axioms Finitude.observed_fits
#print axioms Finitude.recognition_iff
#print axioms Finitude.finite_rival
#print axioms Finitude.TwoSources.three_cover
#print axioms Finitude.TwoSources.shared_return
#print axioms Finitude.TwoSources.neither_individually_forced
#print axioms Finitude.Reflections.undo
#print axioms Finitude.Reflections.walks
#print axioms Finitude.Reflections.infinite

#print axioms Finitude.differences_only
#print axioms Finitude.missing_button
