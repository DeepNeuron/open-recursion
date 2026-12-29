import Std

/-!
PARALLAX-022. Ordinary kernel reduction, no Mathlib dependency.
The lookup tables below are finite mathematical models of synthetic instruments.
Author: Codex (GPT-6), requested by Deep Prasad, 2026-12-26.
-/
namespace Discovery

-- An observable descends to reachable transcripts exactly when it is constant
-- on each fiber. Choosing a representative requires no inverse to the sensor.
theorem descends {A B C : Type} (sensor : A → B) (obs : A → C) :
    (∃ g : {b : B // ∃ a, sensor a = b} → C,
        ∀ a, g ⟨sensor a, a, rfl⟩ = obs a) ↔
    ∀ x y, sensor x = sensor y → obs x = obs y := by
  constructor
  · rintro ⟨g, hg⟩ x y h
    rw [← hg x, ← hg y]
    exact congrArg g (Subtype.ext h)
  · intro h
    exact ⟨fun b => obs (Classical.choose b.property),
      fun a => h _ a (Classical.choose_spec (show ∃ x, sensor x = sensor a from ⟨a, rfl⟩))⟩

theorem fold_transfer {A B : Type} (f : A → A → A) (g : B → B → B) (h : A → B)
    (preserves : ∀ x y, h (f x y) = g (h x) (h y)) (xs : List A) (s : A) :
    h (xs.foldl f s) = (xs.map h).foldl g (h s) := by
  induction xs generalizing s with
  | nil => rfl
  | cons x xs ih => simp only [List.foldl_cons, List.map_cons, ih, preserves]

-- The free category has two objects. Both forward edges have the same
-- endpoints. Only composable words are paths. Empty paths are identities.
inductive Port where | L | R
open Port
inductive Edge : Port → Port → Type where
  | f : Edge L R
  | g : Edge L R
  | r : Edge R L
inductive Path : Port → Port → Type where
  | id {i : Port} : Path i i
  | step {i j k : Port} : Edge i j → Path j k → Path i k

variable {i j k u : Port}
def join {i j k : Port} : Path i j → Path j k → Path i k
  | .id, q => q
  | .step e p, q => .step e (join p q)

theorem id_left (p : Path i j) : join .id p = p := rfl

theorem id_right (p : Path i j) : join p .id = p := by
  induction p with
  | id => rfl
  | step e p ih => simp only [join, ih]

theorem assoc (p : Path i j) (q : Path j k) (s : Path k u) :
    join (join p q) s = join p (join q s) := by
  induction p with
  | id => rfl
  | step e p ih => simp only [join, ih]

abbrev Diagram (A : Type) := ∀ {x y : Port}, Edge x y → A → A

def walk {A : Type} (d : Diagram A) {i j : Port} : Path i j → A → A
  | .id, a => a
  | .step e p, a => walk d p (d e a)

theorem functor_id {A : Type} (d : Diagram A) (a : A) :
    walk d (Path.id (i := i)) a = a := rfl

theorem functor_comp {A : Type} (d : Diagram A) (p : Path i j) (q : Path j k) (a : A) :
    walk d (join p q) a = walk d q (walk d p a) := by
  induction p generalizing a with
  | id => rfl
  | step e p ih => simp only [join, walk, ih]

theorem natural {A B : Type} (d : Diagram A) (t : Diagram B) (η : Port → A → B)
    (square : ∀ {x y : Port} (e : Edge x y) a, η y (d e a) = t e (η x a))
    (p : Path i j) (a : A) : η j (walk d p a) = walk t p (η i a) := by
  induction p generalizing a with
  | id => rfl
  | step e p ih => simp only [walk, ih, square]

inductive S where | a | b | c | d deriving DecidableEq
open S
abbrev Quad (X : Type) := X × X × X × X
abbrev Code := Quad Bool
def get {X : Type} (v : Quad X) : S → X
  | a => v.1
  | b => v.2.1
  | c => v.2.2.1
  | d => v.2.2.2
def states := [a,b,c,d]
def bits := [false,true]
def codes : List Code := bits.flatMap fun w => bits.flatMap fun x =>
  bits.flatMap fun y => bits.map fun z => (w,x,y,z)
def pairs := codes.flatMap fun x => codes.map fun y => (x,y)

theorem complete (v : Code) : v ∈ codes := by
  rcases v with ⟨w,x,y,z⟩
  cases w <;> cases x <;> cases y <;> cases z <;> decide

theorem pair_complete (v : Code × Code) : v ∈ pairs :=
  List.mem_flatMap.mpr ⟨v.1, complete _, List.mem_map.mpr ⟨v.2, complete _, rfl⟩⟩

theorem every (x : S) : x ∈ states := by cases x <;> decide

def onto (v : Code) := states.any (get v) && states.any (fun x => !get v x)

theorem onto_iff (v : Code) : onto v = true ↔ ∀ y : Bool, ∃ x, get v x = y := by
  simp only [onto, Bool.and_eq_true, List.any_eq_true, Bool.not_eq_true']
  constructor
  · rintro ⟨⟨i, _, hi⟩, ⟨j, _, hj⟩⟩ y
    cases y
    · exact ⟨j, hj⟩
    · exact ⟨i, hi⟩
  · intro h
    obtain ⟨i, hi⟩ := h true
    obtain ⟨j, hj⟩ := h false
    exact ⟨⟨i, every i, hi⟩, ⟨j, every j, hj⟩⟩

-- Encode every function on the four states. No hypotheses about unseen inputs.
theorem encode (h : S → Bool) : get (h a,h b,h c,h d) = h := by
  funext x
  cases x <;> rfl

structure Mon where
  rows : Quad (Quad S)
  unit : S
  op : Bool → Bool → Bool
  anchors : List (S × Bool)

def mul (m : Mon) (i j : S) := get (get m.rows i) j

def isMonoid (m : Mon) : Bool :=
  (states.all fun x =>
    decide (mul m m.unit x = x) && decide (mul m x m.unit = x) &&
    states.all fun y => states.all fun z =>
      decide (mul m (mul m x y) z = mul m x (mul m y z))) &&
  (bits.all fun x =>
    decide (m.op false x = x) && decide (m.op x false = x) &&
    bits.all fun y => bits.all fun z =>
      decide (m.op (m.op x y) z = m.op x (m.op y z)))

def hom (m : Mon) (h : Code) : Bool :=
  onto h && !get h m.unit &&
    (m.anchors.all fun p => get h p.1 == p.2) &&
    (states.all fun x => states.all fun y =>
      get h (mul m x y) == m.op (get h x) (get h y))

theorem hom_transfer (m : Mon) (h : Code) (ok : hom m h = true)
    (xs : List S) : get h (xs.foldl (mul m) m.unit) =
      (xs.map (get h)).foldl m.op false := by
  simp only [hom, Bool.and_eq_true, Bool.not_eq_true', List.all_eq_true, beq_iff_eq] at ok
  rw [fold_transfer _ m.op _ (fun x y => ok.2 x (every x) y (every y)), ok.1.1.2]

structure Rig where
  f : Quad S
  g : Quad S
  r : Quad S
  F : Bool → Bool
  G : Bool → Bool
  R' : Bool → Bool
  anchor : S

def fine (s : Rig) : Diagram S
  | _, _, .f => get s.f
  | _, _, .g => get s.g
  | _, _, .r => get s.r

def coarse (s : Rig) : Diagram Bool
  | _, _, .f => s.F
  | _, _, .g => s.G
  | _, _, .r => s.R'

def readout (v : Code × Code) : Port → S → Bool
  | L => get v.1
  | R => get v.2

def commutes (s : Rig) (v : Code × Code) : Bool :=
  onto v.1 && onto v.2 && !get v.1 s.anchor &&
    (states.all fun x =>
       (get v.2 (get s.f x) == s.F (get v.1 x)) &&
       (get v.2 (get s.g x) == s.G (get v.1 x)) &&
       (get v.1 (get s.r x) == s.R' (get v.2 x)))

theorem path_transfer (s : Rig) (v : Code × Code) (ok : commutes s v = true)
    (p : Path i j) (x : S) :
    readout v j (walk (fine s) p x) = walk (coarse s) p (readout v i x) := by
  apply natural
  intro l k e z
  simp only [commutes, Bool.and_eq_true, List.all_eq_true, beq_iff_eq] at ok
  have t := ok.2 z (every z)
  cases e
  · exact t.1.1
  · exact t.1.2
  · exact t.2

theorem hom_exact (m : Mon) (h : Code) :
    h ∈ codes.filter (hom m) ↔ hom m h = true := by
  simp only [List.mem_filter, complete, true_and]

theorem diagram_exact (s : Rig) (v : Code × Code) :
    v ∈ pairs.filter (commutes s) ↔ commutes s v = true := by
  simp only [List.mem_filter, pair_complete, true_and]

def frg : Path L R := .step .f (.step .r (.step .g .id))
def grfr : Path L L := .step .g (.step .r (.step .f (.step .r .id)))

def predictedPaths (s : Rig) (h : Code × Code) : List Bool :=
  states.map (fun x => walk (coarse s) frg (get h.1 x)) ++
  states.map (fun x => walk (coarse s) grfr (get h.1 x))

def predictedProducts (m : Mon) (h : Code) (xs : List (List S)) : List Bool :=
  xs.map fun t => (t.map (get h)).foldl m.op false

-- The finite certificate below is generated from the frozen tables.
set_option maxRecDepth 10000
set_option maxHeartbeats 3000000
def preparations : List (List S) := [[c,c,c],[c,a,c],[c,b,a],[d,c,d],[a,c,c],[d,d,b],[a,c,d],[d,d,d]]

def rotor_native : Mon := ⟨((a,b,c,d),(b,c,d,a),(c,d,a,b),(d,a,b,c)), a, Bool.xor, [(a,false)]⟩
theorem laws_rotor_native : isMonoid rotor_native = true := by decide +kernel
theorem classify_rotor_native : codes.filter (hom rotor_native) =
    [(false,true,false,true)] := by decide +kernel
theorem predict_rotor : predictedProducts rotor_native (false,true,false,true) preparations =
    [false,false,true,false,false,true,true,true] := by decide +kernel
theorem mismatch_rotor : predictedProducts rotor_native (false,true,false,true) preparations ≠
    [false,false,true,false,false,true,true,false] := by decide +kernel

def rotor_renamed : Mon := ⟨((b,a,d,c),(a,b,c,d),(d,c,a,b),(c,d,b,a)), b, Bool.xor, [(b,false)]⟩
theorem laws_rotor_renamed : isMonoid rotor_renamed = true := by decide +kernel
theorem classify_rotor_renamed : codes.filter (hom rotor_renamed) =
    [(false,false,true,true)] := by decide +kernel

def flags_native : Mon := ⟨((a,b,c,d),(b,b,d,d),(c,d,c,d),(d,d,d,d)), a, Bool.or, [(b,true),(c,false)]⟩
theorem laws_flags_native : isMonoid flags_native = true := by decide +kernel
theorem classify_flags_native : codes.filter (hom flags_native) =
    [(false,true,false,true)] := by decide +kernel
theorem predict_flags : predictedProducts flags_native (false,true,false,true) preparations =
    [false,false,true,true,false,true,true,true] := by decide +kernel
theorem mismatch_flags : predictedProducts flags_native (false,true,false,true) preparations ≠
    [false,false,true,true,false,true,true,false] := by decide +kernel

def flags_renamed : Mon := ⟨((a,a,c,c),(a,b,c,d),(c,c,c,c),(c,d,c,d)), b, Bool.or, [(d,true),(a,false)]⟩
theorem laws_flags_renamed : isMonoid flags_renamed = true := by decide +kernel
theorem classify_flags_renamed : codes.filter (hom flags_renamed) =
    [(false,false,true,true)] := by decide +kernel

def spins_native : Mon := ⟨((a,b,c,d),(b,a,d,c),(c,d,a,b),(d,c,b,a)), a, Bool.xor, [(b,true),(c,true)]⟩
theorem laws_spins_native : isMonoid spins_native = true := by decide +kernel
theorem classify_spins_native : codes.filter (hom spins_native) =
    [(false,true,true,false)] := by decide +kernel
theorem predict_spins : predictedProducts spins_native (false,true,true,false) preparations =
    [true,false,false,true,false,true,true,false] := by decide +kernel
theorem mismatch_spins : predictedProducts spins_native (false,true,true,false) preparations ≠
    [true,false,false,true,false,true,true,true] := by decide +kernel

def spins_renamed : Mon := ⟨((b,a,d,c),(a,b,c,d),(d,c,b,a),(c,d,a,b)), b, Bool.xor, [(d,true),(a,true)]⟩
theorem laws_spins_renamed : isMonoid spins_renamed = true := by decide +kernel
theorem classify_spins_renamed : codes.filter (hom spins_renamed) =
    [(true,false,false,true)] := by decide +kernel

def fork_native : Mon := ⟨((a,b,c,d),(b,a,d,c),(c,d,a,b),(d,c,b,a)), a, Bool.xor, [(b,true)]⟩
theorem laws_fork_native : isMonoid fork_native = true := by decide +kernel
theorem classify_fork_native : codes.filter (hom fork_native) =
    [(false,true,false,true),(false,true,true,false)] := by decide +kernel

def fork_renamed : Mon := ⟨((b,a,d,c),(a,b,c,d),(d,c,b,a),(c,d,a,b)), b, Bool.xor, [(d,true)]⟩
theorem laws_fork_renamed : isMonoid fork_renamed = true := by decide +kernel
theorem classify_fork_renamed : codes.filter (hom fork_renamed) =
    [(false,false,true,true),(true,false,false,true)] := by decide +kernel

def jam_native : Mon := ⟨((a,b,c,d),(b,c,d,a),(c,d,a,b),(d,a,b,c)), a, Bool.or, [(a,false)]⟩
theorem laws_jam_native : isMonoid jam_native = true := by decide +kernel
theorem classify_jam_native : codes.filter (hom jam_native) =
    [] := by decide +kernel

def jam_renamed : Mon := ⟨((b,a,d,c),(a,b,c,d),(d,c,a,b),(c,d,b,a)), b, Bool.or, [(b,false)]⟩
theorem laws_jam_renamed : isMonoid jam_renamed = true := by decide +kernel
theorem classify_jam_renamed : codes.filter (hom jam_renamed) =
    [] := by decide +kernel

def cycle_native : Rig := ⟨(b,c,d,a), (a,d,c,b), (d,a,b,c), Bool.not, Bool.not, Bool.not, a⟩
theorem classify_cycle_native : pairs.filter (commutes cycle_native) =
    [((false,true,true,false),(true,true,false,false))] := by decide +kernel
theorem predict_cycle : predictedPaths cycle_native ((false,true,true,false),(true,true,false,false)) =
    [true,false,false,true,false,true,true,false] := by decide +kernel
theorem mismatch_cycle : predictedPaths cycle_native ((false,true,true,false),(true,true,false,false)) ≠
    [true,false,false,true,false,true,true,true] := by decide +kernel

def cycle_renamed : Rig := ⟨(b,a,c,d), (d,c,a,b), (b,a,c,d), Bool.not, Bool.not, Bool.not, b⟩
theorem classify_cycle_renamed : pairs.filter (commutes cycle_renamed) =
    [((true,false,false,true),(true,false,true,false))] := by decide +kernel

def relay_native : Rig := ⟨(b,a,d,c), (c,d,a,b), (a,b,c,d), Bool.not, id, Bool.not, a⟩
theorem classify_relay_native : pairs.filter (commutes relay_native) =
    [((false,false,true,true),(true,true,false,false))] := by decide +kernel
theorem predict_relay : predictedPaths relay_native ((false,false,true,true),(true,true,false,false)) =
    [false,false,true,true,true,true,false,false] := by decide +kernel
theorem mismatch_relay : predictedPaths relay_native ((false,false,true,true),(true,true,false,false)) ≠
    [false,false,true,true,true,true,false,true] := by decide +kernel

def relay_renamed : Rig := ⟨(b,a,d,c), (c,d,a,b), (d,c,b,a), Bool.not, id, Bool.not, b⟩
theorem classify_relay_renamed : pairs.filter (commutes relay_renamed) =
    [((true,false,true,false),(true,false,true,false))] := by decide +kernel

def switch_native : Rig := ⟨(a,b,c,d), (b,c,d,a), (a,b,c,d), Bool.not, id, Bool.not, a⟩
theorem classify_switch_native : pairs.filter (commutes switch_native) =
    [((false,true,false,true),(true,false,true,false))] := by decide +kernel
theorem predict_switch : predictedPaths switch_native ((false,true,false,true),(true,false,true,false)) =
    [false,true,false,true,true,false,true,false] := by decide +kernel
theorem mismatch_switch : predictedPaths switch_native ((false,true,false,true),(true,false,true,false)) ≠
    [false,true,false,true,true,false,true,true] := by decide +kernel

def switch_renamed : Rig := ⟨(d,c,b,a), (b,a,c,d), (d,c,b,a), Bool.not, id, Bool.not, b⟩
theorem classify_switch_renamed : pairs.filter (commutes switch_renamed) =
    [((false,false,true,true),(false,false,true,true))] := by decide +kernel

def split_native : Rig := ⟨(b,c,d,a), (a,d,c,b), (d,a,b,c), Bool.not, id, Bool.not, a⟩
theorem classify_split_native : pairs.filter (commutes split_native) =
    [((false,false,true,true),(false,true,true,false)),((false,true,false,true),(false,true,false,true))] := by decide +kernel

def split_renamed : Rig := ⟨(b,a,c,d), (d,c,a,b), (b,a,c,d), Bool.not, id, Bool.not, b⟩
theorem classify_split_renamed : pairs.filter (commutes split_renamed) =
    [((false,false,true,true),(true,true,false,false)),((true,false,true,false),(true,false,false,true))] := by decide +kernel

def clash_native : Rig := ⟨(a,b,c,d), (a,b,c,d), (a,b,c,d), Bool.not, id, id, a⟩
theorem classify_clash_native : pairs.filter (commutes clash_native) =
    [] := by decide +kernel

def clash_renamed : Rig := ⟨(d,c,b,a), (d,c,b,a), (d,c,b,a), Bool.not, id, id, b⟩
theorem classify_clash_renamed : pairs.filter (commutes clash_renamed) =
    [] := by decide +kernel

-- A nonconstant but incorrect R map is invisible to forecasts starting on L.
def impostor : Code × Code := ((false,true,true,false),(false,false,true,true))
theorem right_numbers_wrong_square :
    predictedPaths cycle_native impostor =
      [true,false,false,true,false,true,true,false] ∧
    commutes cycle_native impostor = false ∧
    get impostor.2 (get cycle_native.f a) ≠ cycle_native.F (get impostor.1 a)
    := by decide +kernel

-- Actual drafts from charts and scanner on switch/native, verified after collection.
def observedDraft : Code × Code := ((false,true,false,true),(false,true,false,true))
theorem live_counterexample :
    predictedPaths switch_native observedDraft =
      [false,true,false,true,true,false,true,false] ∧
    commutes switch_native observedDraft = false ∧
    get observedDraft.2 (get switch_native.f a) = false ∧
    switch_native.F (get observedDraft.1 a) = true := by decide +kernel

end Discovery
