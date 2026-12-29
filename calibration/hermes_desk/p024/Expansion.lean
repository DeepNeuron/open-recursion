import Completeness

/-!
PARALLAX-024. One observable beyond a deficient battery.
Codex (GPT-6), requested by Deep Prasad, 2026-12-26.
-/
namespace Expansion
open Discovery Discovery.S Completeness

def same (ps : Battery) (x y : Code) := ∀ p ∈ ps, reading x p = reading y p
def resolves (ps : Battery) (f : Code → Bool) :=
  ∀ x y, same ps x y → f x = f y → x = y

-- No deterministic postprocessing of an old transcript can split its fibers.
theorem postprocess {α β : Type} (old : Code → α) (g : α → β) {x y : Code}
    (h : old x = old y) : g (old x) = g (old y) := congrArg g h

theorem twice (x y : Bool) : Bool.xor x (Bool.xor x y) = y := by
  cases x <;> cases y <;> rfl

theorem cancel (x y : Code) : diff x (diff x y) = y := by
  simp [diff, twice]

theorem shifted {ps : Battery} {d : Code} (h : blind ps = [d]) (x : Code) :
    same ps x (diff x d) ∧ x ≠ diff x d := by
  have hd : d ∈ blind ps := by simp [h]
  have pair := (List.mem_filter.mp hd).2
  simp only [Bool.and_eq_true] at pair
  constructor
  · apply (collision _ _ _).mp
    rw [cancel]
    exact pair.2
  · intro eq
    have hz := (diff_zero _ _).mpr eq
    rw [cancel] at hz
    exact of_decide_eq_true pair.1 hz

-- A single new bit works precisely when it changes on every old twin pair.
theorem criterion {ps : Battery} {d : Code} (h : blind ps = [d]) (f : Code → Bool) :
    resolves ps f ↔ ∀ x, f x ≠ f (diff x d) := by
  constructor
  · intro ok x eq
    exact (shifted h x).2 (ok _ _ (shifted h x).1 eq)
  · intro changes x y agree eq
    apply Classical.byContradiction
    intro ne
    have hm : diff x y ∈ blind ps := by
      apply List.mem_filter.mpr
      refine ⟨complete _, ?_⟩
      simp only [Bool.and_eq_true]
      exact ⟨decide_eq_true (mt (diff_zero x y).mp ne), (collision _ _ _).mpr agree⟩
    rw [h, List.mem_singleton] at hm
    apply changes x
    rw [← hm, cancel]
    exact eq

-- Ordered gate inputs are probes on the internal return channels.
abbrev Triple (A : Type) := A × A × A
abbrev Pins := Triple Probe
abbrev Bits := Triple Bool

def signal (p : Pins) (x : Code) : Bits :=
  (reading x p.1, reading x p.2.1, reading x p.2.2)

def signature (p : Pins) (d : Code) : Bits :=
  (parity (get d) p.1, parity (get d) p.2.1, parity (get d) p.2.2)

def plus (v d : Bits) : Bits :=
  (Bool.xor v.1 d.1, Bool.xor v.2.1 d.2.1, Bool.xor v.2.2 d.2.2)

theorem change (p : Probe) (x d : Code) :
    reading (diff x d) p = Bool.xor (reading x p) (parity (get d) p) := by
  have eq := parity_diff x (diff x d) p
  rw [cancel] at eq
  rw [eq, twice]

theorem transport (p : Pins) (x d : Code) :
    signal p (diff x d) = plus (signal p x) (signature p d) := by
  simp only [signal, plus, signature, change]

inductive Gate where
  | P | M | S
open Gate

def applyGate (g : Gate) (v : Bits) : Bool :=
  let (x,y,z) := v
  match g with
  | P => Bool.xor (Bool.xor x y) z
  | M => (x && y) || (x && z) || (y && z)
  | Gate.S => if x then y else z

def robust (g : Gate) (d : Bits) := ∀ v, applyGate g v ≠ applyGate g (plus v d)

-- Transfer a certified rule to any new wiring with the same flip signature.
theorem transfer {ps : Battery} {d : Code} (h : blind ps = [d])
    (p : Pins) (g : Gate) (ok : robust g (signature p d)) :
    resolves ps (fun x => applyGate g (signal p x)) := by
  apply (criterion h _).mpr
  intro x
  simp only [transport]
  exact ok _

-- Even an arbitrary Boolean function fails if every available pin is invariant.
theorem sealed {ps bus : Battery} {d : Code} (h : blind ps = [d])
    (fixed : invisible bus d = true) (f : List Bool → Bool) :
    ¬ resolves ps (fun x => f (bus.map (reading x))) := by
  intro ok
  apply (criterion h _).mp ok zero
  apply congrArg f
  apply List.map_congr_left
  intro p hp
  simp only [invisible, List.all_eq_true, Bool.not_eq_true'] at fixed
  rw [change, fixed p hp]
  cases reading zero p <;> rfl

def flips (g : Gate) (d : Bits) : Bool :=
  codes.all fun x => applyGate g x.2 != applyGate g (plus x.2 d)

theorem flips_iff (g : Gate) (d : Bits) : flips g d = true ↔ robust g d := by
  simp only [flips, List.all_eq_true, bne_iff_ne]
  constructor
  · intro ok v
    exact ok (false,v) (complete _)
  · intro ok x _
    exact ok _

def taps (bus : Quad Probe) (d : Code) : Code :=
  (parity (get d) bus.1, parity (get d) bus.2.1, parity (get d) bus.2.2.1,
   parity (get d) bus.2.2.2)

def accept (mask : Code) (g : Gate) (pins : Triple Discovery.S) : Bool :=
  flips g (get mask pins.1, get mask pins.2.1, get mask pins.2.2)

def wire (bus : Quad Probe) (pins : Triple Discovery.S) : Pins :=
  (get bus pins.1, get bus pins.2.1, get bus pins.2.2)

theorem tap (bus : Quad Probe) (d : Code) (i : Discovery.S) :
    parity (get d) (get bus i) = get (taps bus d) i := by cases i <;> rfl

theorem accepted_resolves {ps : Battery} {d : Code} (h : blind ps = [d])
    (bus : Quad Probe) (g : Gate) (pins : Triple Discovery.S)
    (ok : accept (taps bus d) g pins = true) :
    resolves ps (fun x => applyGate g (signal (wire bus pins) x)) := by
  apply transfer h
  simp only [signature, wire, tap]
  exact (flips_iff _ _).mp ok

-- Generated finite panel
set_option maxRecDepth 20000
set_option maxHeartbeats 5000000
def triples : List (Triple Discovery.S) := [(a,b,c),(a,b,d),(a,c,b),(a,c,d),(a,d,b),(a,d,c),(b,a,c),(b,a,d),(b,c,a),(b,c,d),(b,d,a),(b,d,c),(c,a,b),(c,a,d),(c,b,a),(c,b,d),(c,d,a),(c,d,b),(d,a,b),(d,a,c),(d,b,a),(d,b,c),(d,c,a),(d,c,b)]

theorem rules_P :
    [(false,false,false),(false,false,true),(false,true,false),(false,true,true),(true,false,false),(true,false,true),(true,true,false),(true,true,true)].filter (flips Gate.P) = [(false,false,true),(false,true,false),(true,false,false),(true,true,true)] :=
  by decide +kernel

theorem rules_M :
    [(false,false,false),(false,false,true),(false,true,false),(false,true,true),(true,false,false),(true,false,true),(true,true,false),(true,true,true)].filter (flips Gate.M) = [(true,true,true)] :=
  by decide +kernel

theorem rules_S :
    [(false,false,false),(false,false,true),(false,true,false),(false,true,true),(true,false,false),(true,false,true),(true,true,false),(true,true,true)].filter (flips Gate.S) = [(false,true,true)] :=
  by decide +kernel

def bus_mirror_native : Quad Probe := ([a],[b],[c],[d])
theorem check_mirror_native :
    blind rack_relative = [(true,true,true,true)] ∧
    taps bus_mirror_native (true,true,true,true) = (true,true,true,true) ∧
    triples.filter (accept (true,true,true,true) Gate.M) = [(a,b,c),(a,b,d),(a,c,b),(a,c,d),(a,d,b),(a,d,c),(b,a,c),(b,a,d),(b,c,a),(b,c,d),(b,d,a),(b,d,c),(c,a,b),(c,a,d),(c,b,a),(c,b,d),(c,d,a),(c,d,b),(d,a,b),(d,a,c),(d,b,a),(d,b,c),(d,c,a),(d,c,b)] ∧
    triples.filter (accept (true,true,true,true) Gate.S) = [] :=
  by decide +kernel

def bus_mirror_rewired : Quad Probe := ([c],[d],[b],[a])
theorem check_mirror_rewired :
    blind rack_relative = [(true,true,true,true)] ∧
    taps bus_mirror_rewired (true,true,true,true) = (true,true,true,true) ∧
    triples.filter (accept (true,true,true,true) Gate.M) = [(a,b,c),(a,b,d),(a,c,b),(a,c,d),(a,d,b),(a,d,c),(b,a,c),(b,a,d),(b,c,a),(b,c,d),(b,d,a),(b,d,c),(c,a,b),(c,a,d),(c,b,a),(c,b,d),(c,d,a),(c,d,b),(d,a,b),(d,a,c),(d,b,a),(d,b,c),(d,c,a),(d,c,b)] ∧
    triples.filter (accept (true,true,true,true) Gate.S) = [] :=
  by decide +kernel

def bus_bridge_native : Quad Probe := ([a],[b],[c],[d])
theorem check_bridge_native :
    blind rack_coupled = [(true,false,true,false)] ∧
    taps bus_bridge_native (true,false,true,false) = (true,false,true,false) ∧
    triples.filter (accept (true,false,true,false) Gate.M) = [] ∧
    triples.filter (accept (true,false,true,false) Gate.S) = [(b,a,c),(b,c,a),(d,a,c),(d,c,a)] :=
  by decide +kernel

def bus_bridge_rewired : Quad Probe := ([c],[d],[b],[a])
theorem check_bridge_rewired :
    blind rack_coupled = [(true,false,true,false)] ∧
    taps bus_bridge_rewired (true,false,true,false) = (true,false,false,true) ∧
    triples.filter (accept (true,false,false,true) Gate.M) = [] ∧
    triples.filter (accept (true,false,false,true) Gate.S) = [(b,a,d),(b,d,a),(c,a,d),(c,d,a)] :=
  by decide +kernel

def bus_window_native : Quad Probe := ([a],[b],[c],[d])
theorem check_window_native :
    blind rack_aperture = [(true,true,false,true)] ∧
    taps bus_window_native (true,true,false,true) = (true,true,false,true) ∧
    triples.filter (accept (true,true,false,true) Gate.P) = [(a,b,d),(a,d,b),(b,a,d),(b,d,a),(d,a,b),(d,b,a)] ∧
    triples.filter (accept (true,true,false,true) Gate.M) = [(a,b,d),(a,d,b),(b,a,d),(b,d,a),(d,a,b),(d,b,a)] :=
  by decide +kernel

def bus_window_rewired : Quad Probe := ([c],[d],[b],[a])
theorem check_window_rewired :
    blind rack_aperture = [(true,true,false,true)] ∧
    taps bus_window_rewired (true,true,false,true) = (false,true,true,true) ∧
    triples.filter (accept (false,true,true,true) Gate.P) = [(b,c,d),(b,d,c),(c,b,d),(c,d,b),(d,b,c),(d,c,b)] ∧
    triples.filter (accept (false,true,true,true) Gate.M) = [(b,c,d),(b,d,c),(c,b,d),(c,d,b),(d,b,c),(d,c,b)] :=
  by decide +kernel

def bus_splice_native : Quad Probe := ([a,b,c,d],[d],[b],[b,c])
theorem check_splice_native :
    blind rack_relative = [(true,true,true,true)] ∧
    taps bus_splice_native (true,true,true,true) = (false,true,true,false) ∧
    triples.filter (accept (false,true,true,false) Gate.P) = [(a,b,d),(a,c,d),(a,d,b),(a,d,c),(b,a,d),(b,d,a),(c,a,d),(c,d,a),(d,a,b),(d,a,c),(d,b,a),(d,c,a)] ∧
    triples.filter (accept (false,true,true,false) Gate.S) = [(a,b,c),(a,c,b),(d,b,c),(d,c,b)] :=
  by decide +kernel

def bus_splice_rewired : Quad Probe := ([b],[b,c],[d],[a,b,c,d])
theorem check_splice_rewired :
    blind rack_relative = [(true,true,true,true)] ∧
    taps bus_splice_rewired (true,true,true,true) = (true,false,true,false) ∧
    triples.filter (accept (true,false,true,false) Gate.P) = [(a,b,d),(a,d,b),(b,a,d),(b,c,d),(b,d,a),(b,d,c),(c,b,d),(c,d,b),(d,a,b),(d,b,a),(d,b,c),(d,c,b)] ∧
    triples.filter (accept (true,false,true,false) Gate.S) = [(b,a,c),(b,c,a),(d,a,c),(d,c,a)] :=
  by decide +kernel

def bus_fan_native : Quad Probe := ([c,d],[a,d],[a,b],[b])
theorem check_fan_native :
    blind rack_coupled = [(true,false,true,false)] ∧
    taps bus_fan_native (true,false,true,false) = (true,true,true,false) ∧
    triples.filter (accept (true,true,true,false) Gate.M) = [(a,b,c),(a,c,b),(b,a,c),(b,c,a),(c,a,b),(c,b,a)] ∧
    triples.filter (accept (true,true,true,false) Gate.S) = [(d,a,b),(d,a,c),(d,b,a),(d,b,c),(d,c,a),(d,c,b)] :=
  by decide +kernel

def bus_fan_rewired : Quad Probe := ([a,b],[b],[a,d],[c,d])
theorem check_fan_rewired :
    blind rack_coupled = [(true,false,true,false)] ∧
    taps bus_fan_rewired (true,false,true,false) = (true,false,true,true) ∧
    triples.filter (accept (true,false,true,true) Gate.M) = [(a,c,d),(a,d,c),(c,a,d),(c,d,a),(d,a,c),(d,c,a)] ∧
    triples.filter (accept (true,false,true,true) Gate.S) = [(b,a,c),(b,a,d),(b,c,a),(b,c,d),(b,d,a),(b,d,c)] :=
  by decide +kernel

def bus_port_native : Quad Probe := ([d],[b,c,d],[c],[a,b,c])
theorem check_port_native :
    blind rack_aperture = [(true,true,false,true)] ∧
    taps bus_port_native (true,true,false,true) = (true,false,false,false) ∧
    triples.filter (accept (true,false,false,false) Gate.P) = [(a,b,c),(a,b,d),(a,c,b),(a,c,d),(a,d,b),(a,d,c),(b,a,c),(b,a,d),(b,c,a),(b,d,a),(c,a,b),(c,a,d),(c,b,a),(c,d,a),(d,a,b),(d,a,c),(d,b,a),(d,c,a)] ∧
    triples.filter (accept (true,false,false,false) Gate.M) = [] :=
  by decide +kernel

def bus_port_rewired : Quad Probe := ([c],[a,b,c],[b,c,d],[d])
theorem check_port_rewired :
    blind rack_aperture = [(true,true,false,true)] ∧
    taps bus_port_rewired (true,true,false,true) = (false,false,false,true) ∧
    triples.filter (accept (false,false,false,true) Gate.P) = [(a,b,d),(a,c,d),(a,d,b),(a,d,c),(b,a,d),(b,c,d),(b,d,a),(b,d,c),(c,a,d),(c,b,d),(c,d,a),(c,d,b),(d,a,b),(d,a,c),(d,b,a),(d,b,c),(d,c,a),(d,c,b)] ∧
    triples.filter (accept (false,false,false,true) Gate.M) = [] :=
  by decide +kernel

def bus_needle_native : Quad Probe := ([b],[b,c],[b,d],[a,b,c,d])
theorem check_needle_native :
    blind rack_relative = [(true,true,true,true)] ∧
    taps bus_needle_native (true,true,true,true) = (true,false,false,false) ∧
    triples.filter (accept (true,false,false,false) Gate.P) = [(a,b,c),(a,b,d),(a,c,b),(a,c,d),(a,d,b),(a,d,c),(b,a,c),(b,a,d),(b,c,a),(b,d,a),(c,a,b),(c,a,d),(c,b,a),(c,d,a),(d,a,b),(d,a,c),(d,b,a),(d,c,a)] ∧
    triples.filter (accept (true,false,false,false) Gate.M) = [] :=
  by decide +kernel

def bus_needle_rewired : Quad Probe := ([b,d],[a,b,c,d],[b,c],[b])
theorem check_needle_rewired :
    blind rack_relative = [(true,true,true,true)] ∧
    taps bus_needle_rewired (true,true,true,true) = (false,false,false,true) ∧
    triples.filter (accept (false,false,false,true) Gate.P) = [(a,b,d),(a,c,d),(a,d,b),(a,d,c),(b,a,d),(b,c,d),(b,d,a),(b,d,c),(c,a,d),(c,b,d),(c,d,a),(c,d,b),(d,a,b),(d,a,c),(d,b,a),(d,b,c),(d,c,a),(d,c,b)] ∧
    triples.filter (accept (false,false,false,true) Gate.M) = [] :=
  by decide +kernel

def bus_prism_native : Quad Probe := ([b,c,d],[b,c],[c],[a,b,d])
theorem check_prism_native :
    blind rack_relative = [(true,true,true,true)] ∧
    taps bus_prism_native (true,true,true,true) = (true,false,true,true) ∧
    triples.filter (accept (true,false,true,true) Gate.M) = [(a,c,d),(a,d,c),(c,a,d),(c,d,a),(d,a,c),(d,c,a)] ∧
    triples.filter (accept (true,false,true,true) Gate.S) = [(b,a,c),(b,a,d),(b,c,a),(b,c,d),(b,d,a),(b,d,c)] :=
  by decide +kernel

def bus_prism_rewired : Quad Probe := ([c],[a,b,d],[b,c],[b,c,d])
theorem check_prism_rewired :
    blind rack_relative = [(true,true,true,true)] ∧
    taps bus_prism_rewired (true,true,true,true) = (true,true,false,true) ∧
    triples.filter (accept (true,true,false,true) Gate.M) = [(a,b,d),(a,d,b),(b,a,d),(b,d,a),(d,a,b),(d,b,a)] ∧
    triples.filter (accept (true,true,false,true) Gate.S) = [(c,a,b),(c,a,d),(c,b,a),(c,b,d),(c,d,a),(c,d,b)] :=
  by decide +kernel

def bus_split_native : Quad Probe := ([a,b,c],[c],[a,b,d],[b,c,d])
theorem check_split_native :
    blind rack_coupled = [(true,false,true,false)] ∧
    taps bus_split_native (true,false,true,false) = (false,true,true,true) ∧
    triples.filter (accept (false,true,true,true) Gate.P) = [(b,c,d),(b,d,c),(c,b,d),(c,d,b),(d,b,c),(d,c,b)] ∧
    triples.filter (accept (false,true,true,true) Gate.M) = [(b,c,d),(b,d,c),(c,b,d),(c,d,b),(d,b,c),(d,c,b)] :=
  by decide +kernel

def bus_split_rewired : Quad Probe := ([a,b,d],[b,c,d],[c],[a,b,c])
theorem check_split_rewired :
    blind rack_coupled = [(true,false,true,false)] ∧
    taps bus_split_rewired (true,false,true,false) = (true,true,true,false) ∧
    triples.filter (accept (true,true,true,false) Gate.P) = [(a,b,c),(a,c,b),(b,a,c),(b,c,a),(c,a,b),(c,b,a)] ∧
    triples.filter (accept (true,true,true,false) Gate.M) = [(a,b,c),(a,c,b),(b,a,c),(b,c,a),(c,a,b),(c,b,a)] :=
  by decide +kernel

def bus_twin_native : Quad Probe := ([b,d],[a,b,c],[c],[a])
theorem check_twin_native :
    blind rack_coupled = [(true,false,true,false)] ∧
    taps bus_twin_native (true,false,true,false) = (false,false,true,true) ∧
    triples.filter (accept (false,false,true,true) Gate.M) = [] ∧
    triples.filter (accept (false,false,true,true) Gate.S) = [(a,c,d),(a,d,c),(b,c,d),(b,d,c)] :=
  by decide +kernel

def bus_twin_rewired : Quad Probe := ([c],[a],[a,b,c],[b,d])
theorem check_twin_rewired :
    blind rack_coupled = [(true,false,true,false)] ∧
    taps bus_twin_rewired (true,false,true,false) = (true,true,false,false) ∧
    triples.filter (accept (true,true,false,false) Gate.M) = [] ∧
    triples.filter (accept (true,true,false,false) Gate.S) = [(c,a,b),(c,b,a),(d,a,b),(d,b,a)] :=
  by decide +kernel

def bus_pair_native : Quad Probe := ([a],[a,b],[c,d],[a,b,c])
theorem check_pair_native :
    blind rack_aperture = [(true,true,false,true)] ∧
    taps bus_pair_native (true,true,false,true) = (true,false,true,false) ∧
    triples.filter (accept (true,false,true,false) Gate.P) = [(a,b,d),(a,d,b),(b,a,d),(b,c,d),(b,d,a),(b,d,c),(c,b,d),(c,d,b),(d,a,b),(d,b,a),(d,b,c),(d,c,b)] ∧
    triples.filter (accept (true,false,true,false) Gate.S) = [(b,a,c),(b,c,a),(d,a,c),(d,c,a)] :=
  by decide +kernel

def bus_pair_rewired : Quad Probe := ([c,d],[a,b,c],[a,b],[a])
theorem check_pair_rewired :
    blind rack_aperture = [(true,true,false,true)] ∧
    taps bus_pair_rewired (true,true,false,true) = (true,false,false,true) ∧
    triples.filter (accept (true,false,false,true) Gate.P) = [(a,b,c),(a,c,b),(b,a,c),(b,c,a),(b,c,d),(b,d,c),(c,a,b),(c,b,a),(c,b,d),(c,d,b),(d,b,c),(d,c,b)] ∧
    triples.filter (accept (true,false,false,true) Gate.S) = [(b,a,d),(b,d,a),(c,a,d),(c,d,a)] :=
  by decide +kernel

def bus_crown_native : Quad Probe := ([d],[a,b,c,d],[b,d],[b,c])
theorem check_crown_native :
    blind rack_aperture = [(true,true,false,true)] ∧
    taps bus_crown_native (true,true,false,true) = (true,true,false,true) ∧
    triples.filter (accept (true,true,false,true) Gate.M) = [(a,b,d),(a,d,b),(b,a,d),(b,d,a),(d,a,b),(d,b,a)] ∧
    triples.filter (accept (true,true,false,true) Gate.S) = [(c,a,b),(c,a,d),(c,b,a),(c,b,d),(c,d,a),(c,d,b)] :=
  by decide +kernel

def bus_crown_rewired : Quad Probe := ([b,d],[b,c],[a,b,c,d],[d])
theorem check_crown_rewired :
    blind rack_aperture = [(true,true,false,true)] ∧
    taps bus_crown_rewired (true,true,false,true) = (false,true,true,true) ∧
    triples.filter (accept (false,true,true,true) Gate.M) = [(b,c,d),(b,d,c),(c,b,d),(c,d,b),(d,b,c),(d,c,b)] ∧
    triples.filter (accept (false,true,true,true) Gate.S) = [(a,b,c),(a,b,d),(a,c,b),(a,c,d),(a,d,b),(a,d,c)] :=
  by decide +kernel

def bus_sealed0_native : Quad Probe := ([a,b],[c,d],[b,c],[a,c])
theorem check_sealed0_native :
    blind rack_relative = [(true,true,true,true)] ∧
    taps bus_sealed0_native (true,true,true,true) = (false,false,false,false) ∧
    triples.filter (accept (false,false,false,false) Gate.P) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.M) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.S) = [] :=
  by decide +kernel
theorem blocked_sealed0_native (f : List Bool → Bool) :
    ¬ resolves rack_relative (fun x => f ([[a,b],[c,d],[b,c],[a,c]].map (reading x))) :=
  sealed (check_sealed0_native.1) (by decide +kernel) f

def bus_sealed0_rewired : Quad Probe := ([b,c],[a,c],[c,d],[a,b])
theorem check_sealed0_rewired :
    blind rack_relative = [(true,true,true,true)] ∧
    taps bus_sealed0_rewired (true,true,true,true) = (false,false,false,false) ∧
    triples.filter (accept (false,false,false,false) Gate.P) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.M) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.S) = [] :=
  by decide +kernel
theorem blocked_sealed0_rewired (f : List Bool → Bool) :
    ¬ resolves rack_relative (fun x => f ([[b,c],[a,c],[c,d],[a,b]].map (reading x))) :=
  sealed (check_sealed0_rewired.1) (by decide +kernel) f

def bus_sealed1_native : Quad Probe := ([b],[a,b,c],[b,d],[a,c])
theorem check_sealed1_native :
    blind rack_coupled = [(true,false,true,false)] ∧
    taps bus_sealed1_native (true,false,true,false) = (false,false,false,false) ∧
    triples.filter (accept (false,false,false,false) Gate.P) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.M) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.S) = [] :=
  by decide +kernel
theorem blocked_sealed1_native (f : List Bool → Bool) :
    ¬ resolves rack_coupled (fun x => f ([[b],[a,b,c],[b,d],[a,c]].map (reading x))) :=
  sealed (check_sealed1_native.1) (by decide +kernel) f

def bus_sealed1_rewired : Quad Probe := ([b,d],[a,c],[a,b,c],[b])
theorem check_sealed1_rewired :
    blind rack_coupled = [(true,false,true,false)] ∧
    taps bus_sealed1_rewired (true,false,true,false) = (false,false,false,false) ∧
    triples.filter (accept (false,false,false,false) Gate.P) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.M) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.S) = [] :=
  by decide +kernel
theorem blocked_sealed1_rewired (f : List Bool → Bool) :
    ¬ resolves rack_coupled (fun x => f ([[b,d],[a,c],[a,b,c],[b]].map (reading x))) :=
  sealed (check_sealed1_rewired.1) (by decide +kernel) f

def bus_sealed2_native : Quad Probe := ([a,d],[a,b],[b,d],[b,c,d])
theorem check_sealed2_native :
    blind rack_aperture = [(true,true,false,true)] ∧
    taps bus_sealed2_native (true,true,false,true) = (false,false,false,false) ∧
    triples.filter (accept (false,false,false,false) Gate.P) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.M) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.S) = [] :=
  by decide +kernel
theorem blocked_sealed2_native (f : List Bool → Bool) :
    ¬ resolves rack_aperture (fun x => f ([[a,d],[a,b],[b,d],[b,c,d]].map (reading x))) :=
  sealed (check_sealed2_native.1) (by decide +kernel) f

def bus_sealed2_rewired : Quad Probe := ([b,d],[b,c,d],[a,b],[a,d])
theorem check_sealed2_rewired :
    blind rack_aperture = [(true,true,false,true)] ∧
    taps bus_sealed2_rewired (true,true,false,true) = (false,false,false,false) ∧
    triples.filter (accept (false,false,false,false) Gate.P) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.M) = [] ∧
    triples.filter (accept (false,false,false,false) Gate.S) = [] :=
  by decide +kernel
theorem blocked_sealed2_rewired (f : List Bool → Bool) :
    ¬ resolves rack_aperture (fun x => f ([[b,d],[b,c,d],[a,b],[a,d]].map (reading x))) :=
  sealed (check_sealed2_rewired.1) (by decide +kernel) f

end Expansion
