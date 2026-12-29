import Structure

/-!
PARALLAX-023. Theories with the same L readout and different R readouts.
The imported Structure module is the exact PARALLAX-022 certificate.
Authored by Codex (GPT-6) at Deep Prasad's request, 2026-12-26.
-/
namespace Completeness
open Discovery Discovery.S

-- Even an unlimited number of paths from L cannot inspect the R component
-- if readout happens only once at the start of the reduced path.
theorem old_blind (s : Rig) (l x y : Code) :
    predictedPaths s (l,x) = predictedPaths s (l,y) := rfl

theorem any_from_L (s : Rig) (l x y : Code) (i : S) {j : Port} (p : Path .L j) :
    walk (coarse s) p (readout (l,x) .L i) =
    walk (coarse s) p (readout (l,y) .L i) := rfl

abbrev Probe := List S
abbrev Battery := List Probe

def parity (h : S → Bool) : Probe → Bool
  | [] => false
  | i :: is => Bool.xor (h i) (parity h is)

def diff (x y : Code) : Code :=
  (Bool.xor x.1 y.1, Bool.xor x.2.1 y.2.1,
   Bool.xor x.2.2.1 y.2.2.1, Bool.xor x.2.2.2 y.2.2.2)

def zero : Code := (false,false,false,false)

theorem get_diff (x y : Code) (i : S) :
    get (diff x y) i = Bool.xor (get x i) (get y i) := by cases i <;> rfl

theorem xor_four (a b c d : Bool) :
    Bool.xor (Bool.xor a b) (Bool.xor c d) =
    Bool.xor (Bool.xor a c) (Bool.xor b d) := by
  cases a <;> cases b <;> cases c <;> cases d <;> decide

-- In each of the three rigs r flips the reduced bit.
def reading (x : Code) := parity (fun i => !get x i)

theorem parity_diff (x y : Code) (p : Probe) :
    parity (get (diff x y)) p = Bool.xor (reading x p) (reading y p) := by
  induction p with
  | nil => rfl
  | cons i p ih =>
    simp only [reading, parity] at *
    rw [get_diff, ih, xor_four (!get x i)]
    cases get x i <;> cases get y i <;> rfl

theorem xor_zero (x y : Bool) : Bool.xor x y = false ↔ x = y := by
  cases x <;> cases y <;> decide

theorem diff_zero (x y : Code) : diff x y = zero ↔ x = y := by
  simp [diff, zero, xor_zero, Prod.ext_iff]

def invisible (ps : Battery) (delta : Code) :=
  ps.all fun p => !(parity (get delta) p)

theorem collision (ps : Battery) (x y : Code) :
    invisible ps (diff x y) = true ↔ ∀ p ∈ ps, reading x p = reading y p := by
  simp only [invisible, List.all_eq_true, Bool.not_eq_true', parity_diff, xor_zero]

def blind (ps : Battery) := codes.filter fun delta => decide (delta ≠ zero) && invisible ps delta

-- The checker accepts precisely when no two maps produce the same readings.
theorem exact (ps : Battery) :
    blind ps = [] ↔ ∀ x y, (∀ p ∈ ps, reading x p = reading y p) → x = y := by
  constructor
  · intro empty x y agree
    apply Classical.byContradiction
    intro ne
    have h : diff x y ∈ blind ps := by
      apply List.mem_filter.mpr
      refine ⟨complete _, ?_⟩
      simp only [Bool.and_eq_true]
      exact ⟨decide_eq_true (mt (diff_zero x y).mp ne), (collision ps x y).mpr agree⟩
    rw [empty] at h
    exact List.not_mem_nil h
  · intro inj
    apply List.eq_nil_iff_forall_not_mem.mpr
    intro t ht
    have ht' := (List.mem_filter.mp ht).2
    simp only [Bool.and_eq_true] at ht'
    have hz : diff t zero = t := by simp [diff, zero]
    have hi : invisible ps (diff t zero) = true := by rw [hz]; exact ht'.2
    exact of_decide_eq_true ht'.1 (inj t zero ((collision ps t zero).mp hi))

def choose : Nat → Battery → List Battery
  | 0, _ => [[]]
  | _+1, [] => []
  | n+1, p :: ps => ((choose n ps).map (p :: ·)) ++ choose (n+1) ps

-- Check the actual detector, including the error made in the archived drafts.
def recorded (s : Rig) (l : Code) (p : Probe) :=
  parity (fun i => get l (get s.r i)) p

def agrees (s : Rig) (l x : Code) :=
  states.all fun i => get l (get s.r i) == s.R' (get x i)

def relativeOnly : Battery := [[a,b],[c,d],[b,c],[a,c],[a,b,c,d],[a,d],[b,d]]

theorem archived :
    predictedPaths switch_native observedDraft = [false,true,false,true,true,false,true,false] ∧
    commutes switch_native observedDraft = false ∧
    relativeOnly.all (fun p => reading observedDraft.2 p == recorded switch_native observedDraft.1 p) = true ∧
    reading observedDraft.2 [a] = true ∧ recorded switch_native observedDraft.1 [a] = false :=
  by decide +kernel

-- Generated finite checks
set_option maxRecDepth 20000
set_option maxHeartbeats 5000000

theorem calibration_cycle :
    cycle_native.R' false = true ∧ cycle_native.R' true = false ∧
    predictedPaths cycle_native ((false,true,true,false),zero) = [true,false,false,true,false,true,true,false] ∧
    codes.filter (agrees cycle_native (false,true,true,false)) = [(true,true,false,false)] ∧
    (codes.filter fun h => commutes cycle_native ((false,true,true,false),h)) = [(true,true,false,false)] :=
  by decide +kernel

theorem calibration_relay :
    relay_native.R' false = true ∧ relay_native.R' true = false ∧
    predictedPaths relay_native ((false,false,true,true),zero) = [false,false,true,true,true,true,false,false] ∧
    codes.filter (agrees relay_native (false,false,true,true)) = [(true,true,false,false)] ∧
    (codes.filter fun h => commutes relay_native ((false,false,true,true),h)) = [(true,true,false,false)] :=
  by decide +kernel

theorem calibration_switch :
    switch_native.R' false = true ∧ switch_native.R' true = false ∧
    predictedPaths switch_native ((false,true,false,true),zero) = [false,true,false,true,true,false,true,false] ∧
    codes.filter (agrees switch_native (false,true,false,true)) = [(true,false,true,false)] ∧
    (codes.filter fun h => commutes switch_native ((false,true,false,true),h)) = [(true,false,true,false)] :=
  by decide +kernel

def rack_anchor : Battery := [[a,b],[b,c],[a,c],[a],[b,d],[c,d],[a,d]]
theorem classify_anchor :
    blind rack_anchor = [] ∧
    (choose 4 rack_anchor).map blind = [
      [(false,false,false,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[],
      [],[],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],
      [],[],[],[(true,true,true,true)],[(true,true,true,true)],
      [(true,true,true,true)],[],[(false,false,true,false)],[],[(true,true,true,true)],
      [],[],[],[(true,true,true,true)],[(true,true,true,true)],
      [(true,true,true,true)],[(false,true,true,true)],[],[],[(true,true,true,true)],
      [],[],[(false,true,false,false)],[(true,true,true,true)],[]
    ] := by decide +kernel

def rack_fork : Battery := [[a,b,c],[b,d],[a,b,c,d],[b,c],[a,b],[c],[c,d]]
theorem classify_fork :
    blind rack_fork = [] ∧
    (choose 4 rack_fork).map blind = [
      [],[],[],[],[],
      [],[(false,true,true,true)],[(true,true,false,true)],[],[],
      [],[],[],[(true,true,false,false)],[(true,true,false,false)],
      [(true,true,false,false)],[(false,false,false,true)],[],[],[(true,true,false,false)],
      [(true,true,true,true)],[],[(true,true,true,true)],[],[(true,true,true,true)],
      [],[],[(true,true,true,true)],[(true,false,false,false)],[],
      [],[(true,true,true,true)],[],[(true,true,false,false)],[]
    ] := by decide +kernel

def rack_loop : Battery := [[a,b,c,d],[a,d],[b,c,d],[a,c,d],[a,b],[a,b,d],[a,b,c]]
theorem classify_loop :
    blind rack_loop = [] ∧
    (choose 4 rack_loop).map blind = [
      [],[],[],[(false,true,true,false)],[],
      [(true,false,false,true)],[],[],[],[],
      [(false,false,true,true)],[],[],[],[],
      [],[],[],[],[(true,true,false,false)],
      [(true,true,false,true)],[],[(true,true,false,true)],[],[(true,true,false,true)],
      [(true,false,true,true)],[],[(true,true,false,true)],[],[],
      [(true,true,true,false)],[(true,true,false,true)],[],[],[]
    ] := by decide +kernel

def rack_gate : Battery := [[b],[b,c],[c],[d],[c,d],[a,b],[b,d]]
theorem classify_gate :
    blind rack_gate = [] ∧
    (choose 4 rack_gate).map blind = [
      [(true,false,false,false)],[(true,false,false,false)],[(false,false,false,true)],[(true,false,false,false)],[(true,false,false,false)],
      [],[(true,false,false,false)],[],[(true,false,false,false)],[],
      [(true,false,false,false)],[],[(true,false,false,false)],[],[(true,false,false,false)],
      [],[],[(true,false,false,false)],[(false,false,true,false)],[],
      [(true,false,false,false)],[],[(true,false,false,false)],[],[(true,false,false,false)],
      [],[],[(true,false,false,false)],[],[(true,true,true,true)],
      [(true,true,false,false)],[(true,false,false,false)],[],[],[]
    ] := by decide +kernel

def rack_cross : Battery := [[a,b,d],[a],[a,c],[a,d],[b,c,d],[b],[b,c]]
theorem classify_cross :
    blind rack_cross = [] ∧
    (choose 4 rack_cross).map blind = [
      [],[(false,true,false,true)],[],[],[],
      [(false,false,true,false)],[],[],[],[],
      [(true,false,true,true)],[(true,false,true,true)],[],[(true,false,true,true)],[(true,true,true,false)],
      [],[(true,false,true,true)],[],[(true,false,false,true)],[],
      [],[],[],[],[],
      [(false,false,false,true)],[],[(false,true,true,false)],[],[],
      [(true,false,true,true)],[],[],[],[]
    ] := by decide +kernel

def rack_bridge : Battery := [[a,c],[a,b,c,d],[b],[a,d],[a,b,c],[b,d],[a]]
theorem classify_bridge :
    blind rack_bridge = [] ∧
    (choose 4 rack_bridge).map blind = [
      [],[(true,false,true,false)],[(true,false,true,false)],[],[],
      [(true,true,true,true)],[],[(true,false,true,false)],[],[(false,true,false,true)],
      [(true,false,true,true)],[],[],[(true,false,true,false)],[(false,false,false,true)],
      [],[],[],[],[],
      [],[],[],[(true,false,true,false)],[],
      [],[],[(false,true,true,false)],[],[],
      [],[],[(false,false,true,false)],[],[]
    ] := by decide +kernel

def rack_relative : Battery := [[a,b],[c,d],[b,c],[a,c],[a,b,c,d],[a,d],[b,d]]
theorem classify_relative :
    blind rack_relative = [(true,true,true,true)] ∧
    (choose 4 rack_relative).map blind = [
      [(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],
      [(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],
      [(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],
      [(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],
      [(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],
      [(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],
      [(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)],[(true,true,true,true)]
    ] := by decide +kernel

def rack_coupled : Battery := [[b],[a,b,c],[b,d],[a,c],[d],[a,c,d],[a,b,c,d]]
theorem classify_coupled :
    blind rack_coupled = [(true,false,true,false)] ∧
    (choose 4 rack_coupled).map blind = [
      [(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],
      [(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],
      [(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],
      [(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],
      [(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],
      [(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],
      [(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)],[(true,false,true,false)]
    ] := by decide +kernel

def rack_aperture : Battery := [[a,d],[a,b],[b,d],[b,c,d],[a,b,c],[a,c,d],[c]]
theorem classify_aperture :
    blind rack_aperture = [(true,true,false,true)] ∧
    (choose 4 rack_aperture).map blind = [
      [(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],
      [(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],
      [(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],
      [(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],
      [(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],
      [(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],
      [(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)],[(true,true,false,true)]
    ] := by decide +kernel

end Completeness
