import Std
namespace Sovereign10

-- A port has a truth bit plus a response to the disturbance state.
-- The response need not have any particular bit width.
variable {State : Type}
abbrev Effect (State : Type) := State → Bool

def parity (xs : List Bool) := xs.foldr Bool.xor false
def readAll (fs : List (Effect State)) (truth : Bool) (s : State) :=
  fs.map fun f => truth ^^ f s

theorem toggled (xs : List Bool) (x : Bool) :
    parity (xs.map (fun b => x ^^ b)) = ((if xs.length % 2 = 1 then x else false) ^^ parity xs) := by
  induction xs with
  | nil => simp [parity]
  | cons b xs ih =>
    change ((x ^^ b) ^^ parity (List.map (fun v => x ^^ v) xs)) =
      ((if (xs.length + 1) % 2 = 1 then x else false) ^^ (b ^^ parity xs))
    rw [ih]
    by_cases h : xs.length % 2 = 1
    · have g : (xs.length + 1) % 2 ≠ 1 := by omega
      rw [if_pos h, if_neg g]
      cases x <;> cases b <;> cases parity xs <;> decide
    · have g : (xs.length + 1) % 2 = 1 := by omega
      rw [if_neg h, if_pos g]
      cases x <;> cases b <;> cases parity xs <;> decide

-- For any selected list of odd length with even total error in every state.
theorem recover (fs : List (Effect State)) (odd : fs.length % 2 = 1)
    (cancel : ∀ s, parity (fs.map (fun f => f s)) = false) (x : Bool) (s : State) :
    parity (readAll fs x s) = x := by
  have h := toggled (fs.map (fun f => f s)) x
  rw [List.length_map, if_pos odd, cancel, List.map_map] at h
  simpa [readAll, Function.comp_def] using h

-- Rows are the selected instruments. Columns are independently activated switches.
-- Additivity makes a many-switch effect a parity of the individual pulse effects.
variable {Port Switch : Type}
def total (effect : Port → Switch → Bool) (active : List Switch) (p : Port) :=
  parity (active.map (effect p))

theorem combineEffects (ports : List Port) (a b : Port → Bool) :
    parity (ports.map (fun p => a p ^^ b p)) =
      (parity (ports.map a) ^^ parity (ports.map b)) := by
  induction ports with
  | nil => rfl
  | cons p ps ih =>
    change ((a p ^^ b p) ^^ parity (ps.map (fun i => a i ^^ b i))) =
      ((a p ^^ parity (ps.map a)) ^^ (b p ^^ parity (ps.map b)))
    rw [ih]
    cases a p <;> cases b p <;> cases parity (ps.map a) <;> cases parity (ps.map b) <;> rfl

theorem pulsesSuffice (ports : List Port) (effect : Port → Switch → Bool)
    (even : ∀ j, parity (ports.map (fun p => effect p j)) = false) (active : List Switch) :
    parity (ports.map (total effect active)) = false := by
  induction active with
  | nil =>
    clear even
    induction ports with
    | nil => rfl
    | cons p ps ih =>
      change (false ^^ parity (ps.map (total effect []))) = false
      rw [ih]
      rfl
  | cons j js ih =>
    change parity (ports.map (fun p => effect p j ^^ total effect js p)) = false
    rw [combineEffects ports (fun p => effect p j) (total effect js), even, ih]
    rfl

theorem fromCalibration (ports : List Port) (effect : Port → Switch → Bool)
    (odd : ports.length % 2 = 1)
    (even : ∀ j, parity (ports.map (fun p => effect p j)) = false)
    (active : List Switch) (x : Bool) :
    parity (ports.map (fun p => x ^^ total effect active p)) = x := by
  have h := toggled (ports.map (total effect active)) x
  rw [List.length_map, if_pos odd, pulsesSuffice ports effect even, List.map_map] at h
  simpa [Function.comp_def] using h

#print axioms fromCalibration

-- Reversible interventions reveal a single disturbance response despite an unknown baseline.
theorem pulse (x b : Bool) : (x ^^ (x ^^ b)) = b := by
  cases x <;> cases b <;> rfl

-- Shared responses around a triangle remove all three disturbances.
theorem triangle (x a b c : Bool) :
    ((x ^^ a ^^ b) ^^ (x ^^ a ^^ c) ^^ (x ^^ b ^^ c)) = x := by
  cases x <;> cases a <;> cases b <;> cases c <;> rfl

def majority (x y z : Bool) := (x && y) || (x && z) || (y && z)
theorem disjointVote (x a b c : Bool)
    (h : ((a && b) || (b && c) || (a && c)) = false) :
    majority (x ^^ a) (x ^^ b) (x ^^ c) = x := by
  cases x <;> cases a <;> cases b <;> cases c <;> simp_all [majority]

-- Opposite truths with a common transcript rule out *every* exact decoder.
theorem ambiguity (fs : List (Effect State)) (s t : State)
    (anti : ∀ f ∈ fs, f s = !(f t)) :
    readAll fs false s = readAll fs true t := by
  unfold readAll
  apply List.map_congr_left
  intro f h
  rw [anti f h]
  cases f t <;> rfl

theorem noDecoder (fs : List (Effect State)) (s t : State)
    (anti : ∀ f ∈ fs, f s = !(f t)) (decode : List Bool → Bool) :
    ¬ ∀ x u, decode (readAll fs x u) = x := by
  intro ok
  have h := ok false s
  rw [ambiguity fs s t anti, ok] at h
  contradiction

-- This common collision propagates to any chosen list of port effects.
theorem exclusive (all chosen : List (Effect State)) (sub : ∀ f ∈ chosen, f ∈ all)
    (s t : State) (anti : ∀ f ∈ all, f s = !(f t))
    (odd : chosen.length % 2 = 1)
    (cancel : ∀ u, parity (chosen.map (fun f => f u)) = false) : False :=
  noDecoder chosen s t (fun f h => anti f (sub f h)) parity (recover chosen odd cancel)

-- An untested interaction can vanish on the baseline and every single pulse.
theorem invisibleInteraction :
    (∀ a b : Bool, (a && b) = false → (false ^^ (a && b)) = false) ∧
      (false ^^ (true && true)) ≠ false := by decide

#print axioms recover
#print axioms noDecoder
#print axioms exclusive
end Sovereign10
