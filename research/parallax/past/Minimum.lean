import Std

/- The output includes the next free observation. States can themselves be
   histories. Only admissible histories should inhabit S. -/
namespace Past

structure Machine (S A V Y : Type) where
  view : S → V
  step : S → A → S
  emit : S → A → Y

namespace Machine
variable {S A V Y M : Type} (g : Machine S A V Y)

def trace (s : S) : List A → List (Y × V)
  | [] => []
  | a :: w => (g.emit s a, g.view (g.step s a)) :: trace (g.step s a) w

/-- Readout and update are single valued on reachable (view, memory, action)
    triples. A skipped output or a terminal action needs its own symbol. -/
def Online (m : S → M) : Prop :=
  ∀ s t, g.view s = g.view t → m s = m t → ∀ a,
    g.emit s a = g.emit t a ∧
    g.view (g.step s a) = g.view (g.step t a) ∧
    m (g.step s a) = m (g.step t a)

theorem necessary {m : S → M} (ok : g.Online m) {s t : S}
    (hv : g.view s = g.view t) (hm : m s = m t) : g.trace s = g.trace t := by
  funext w
  induction w generalizing s t with
  | nil => rfl
  | cons a w ih =>
    obtain ⟨e, v, u⟩ := ok s t hv hm a
    rw [trace, trace, e, v, ih v u]

theorem derivative {s t : S} (h : g.trace s = g.trace t) (a : A) :
    g.emit s a = g.emit t a ∧ g.view (g.step s a) = g.view (g.step t a) ∧
    g.trace (g.step s a) = g.trace (g.step t a) := by
  have first := (List.cons.inj (congrFun h [a])).1
  exact ⟨congrArg Prod.fst first, congrArg Prod.snd first,
    funext fun w => (List.cons.inj (congrFun h (a :: w))).2⟩

theorem sufficient : g.Online g.trace :=
  fun _ _ _ h a => g.derivative h a

/-- Distinct attainable predictive functions at a given view. -/
def Fibre (v : V) := {f : List A → List (Y × V) // ∃ s, g.view s = v ∧ g.trace s = f}

def point (s : S) : g.Fibre (g.view s) := ⟨g.trace s, s, rfl, rfl⟩

/-- Exact memory criterion, including infinite sets. A different codebook
    can be used under each free view. No enumeration of histories assumed. -/
theorem capacity :
    (∃ m : S → M, g.Online m) ↔
    ∀ v, ∃ code : g.Fibre v → M, ∀ x y, code x = code y → x = y := by
  constructor
  · rintro ⟨m, ok⟩ v
    let rep := fun x : g.Fibre v => Classical.choose x.property
    have spec (x : g.Fibre v) : g.view (rep x) = v ∧ g.trace (rep x) = x.val :=
      Classical.choose_spec x.property
    refine ⟨fun x => m (rep x), ?_⟩
    intro x y e
    apply Subtype.ext
    exact (spec x).2.symm.trans ((g.necessary ok
      ((spec x).1.trans (spec y).1.symm) e).trans (spec y).2)
  · intro h
    let enc := fun v => Classical.choose (h v)
    let m := fun s => enc (g.view s) (g.point s)
    have agree {s t : S} (hv : g.view s = g.view t) :
        m s = m t ↔ g.trace s = g.trace t := by
      have lemmaAux (v w : V) (x : g.Fibre v) (y : g.Fibre w) (eq : v = w) :
          enc v x = enc w y ↔ x.val = y.val := by
        subst w
        exact ⟨fun hxy => congrArg Subtype.val (Classical.choose_spec (h v) x y hxy),
          fun hxy => congrArg (enc v) (Subtype.ext hxy)⟩
      exact lemmaAux _ _ (g.point s) (g.point t) hv
    refine ⟨m, ?_⟩
    intro s t hv hm a
    obtain ⟨e, v, u⟩ := g.derivative ((agree hv).mp hm) a
    exact ⟨e, v, (agree v).mpr u⟩
end Machine

/-- If acquisition already erased the distinction, even an unbounded
    record of that evidence cannot implement an exact online code. -/
theorem erased {S A V Y E M : Type} (g : Machine S A V Y) (evidence : S → E)
    {s t : S} (hv : g.view s = g.view t) (he : evidence s = evidence t)
    (word : List A) (diff : g.trace s word ≠ g.trace t word) (encode : E → M) :
    ¬ g.Online (encode ∘ evidence) := by
  intro ok
  exact diff (congrFun (g.necessary ok hv (congrArg encode he)) word)

/-- A latch. Even the last k action/output pairs can be identical for
    arbitrary k, although a single retained bit always suffices. -/
inductive Cmd | idle | read | write (b : Bool)
def latch : Machine Bool Cmd Unit Bool where
  view _ := ()
  step s a := match a with | .write b => b | _ => s
  emit s a := match a with | .read => s | _ => false

theorem idleTrace (k : Nat) (s : Bool) :
    latch.trace s (List.replicate k .idle) = List.replicate k (false, ()) := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [List.replicate_succ, List.replicate_succ, Machine.trace]
    exact congrArg (List.cons (false, ())) ih

theorem noWindow (k : Nat) :
    let w := List.replicate k Cmd.idle
    let s := latch.step false (.write false)
    let t := latch.step false (.write true)
    latch.trace s w = latch.trace t w ∧
    latch.trace s (w ++ [.read]) ≠ latch.trace t (w ++ [.read]) := by
  dsimp only
  constructor
  · rw [idleTrace, idleTrace]
  · induction k with
    | zero => decide
    | succ k ih =>
      rw [List.replicate_succ, List.cons_append, Machine.trace, Machine.trace]
      exact fun h => ih (List.cons.inj h).2

theorem bitExact : latch.Online id ∧ ¬ ∃ m : Bool → Unit, latch.Online m := by
  constructor
  · intro s t _ h a
    cases (show s = t from h)
    exact ⟨rfl,rfl,rfl⟩
  · rintro ⟨m,ok⟩
    exact Bool.false_ne_true (ok false true rfl (Subsingleton.elim _ _) .read).1

/-- Serial readout of a tape. Restrict to length n tapes at the initial
    cut. An n-step query recovers all n bits. -/
def tape : Machine (List Bool) Unit Unit Bool where
  view _ := ()
  step s _ := s.tail
  emit s _ := s.headD false

theorem recover (s : List Bool) :
    (tape.trace s (List.replicate s.length ())).map Prod.fst = s := by
  induction s with
  | nil => rfl
  | cons b s ih =>
    rw [List.length_cons, List.replicate_succ, Machine.trace, List.map_cons]
    exact congrArg (List.cons b) ih

theorem tapeBound {M : Type} {m : List Bool → M} (ok : tape.Online m)
    (s t : List Bool) (len : s.length = t.length) (e : m s = m t) : s = t := by
  have h := tape.necessary ok (s := s) (t := t) rfl e
  calc
    s = _ := (recover s).symm
    _ = t := by rw [h, len, recover]

/-- A valid snapshot can fail to update. -/
theorem oneStepGap : ¬ tape.Online (fun s => s.headD false) := by
  intro h
  exact Bool.false_ne_true (h [false,false] [false,true] rfl rfl ()).2.2

#print axioms erased
#print axioms tapeBound
#print axioms oneStepGap
#print axioms Machine.capacity
#print axioms noWindow
#print axioms bitExact
end Past
