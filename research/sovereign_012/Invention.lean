import Std
namespace Invention

variable {World Probe Value : Type}
inductive Protocol (P V : Type) where
  | done (answer : Bool)
  | ask (probe : P) (next : V → Protocol P V)

def run (sensor : World → Probe → Value) (w : World) : Protocol Probe Value → Bool
  | .done answer => answer
  | .ask p k => run sensor w (k (sensor w p))

-- If the interface erases a distinction, even adaptive post-processing fails.
theorem oldBlind (sensor : World → Probe → Value) (u v : World)
    (same : ∀ p, sensor u p = sensor v p) (program : Protocol Probe Value) :
    run sensor u program = run sensor v program := by
  induction program with
  | done => rfl
  | ask p k ih => rw [run, run, same p, ih]

theorem fresh (old : World → Probe → Value) (new : World → Nat) (u v : World)
    (same : ∀ p, old u p = old v p) (different : new u ≠ new v) :
    ¬ ∃ f : (Probe → Value) → Nat, ∀ w, new w = f (old w) := by
  rintro ⟨f, h⟩
  exact different (by rw [h u, h v, funext same])

-- The device reads a full circular period. Taps are integer delays.
def lit (w : List Bool) (t d : Nat) : Bool :=
  w[(t + w.length - d % w.length) % w.length]?.getD false

def meter (w : List Bool) (taps : List Nat) : Nat :=
  ((List.range w.length).filter fun t => taps.all (lit w t)).length

def a := [false,false,true,false,true,true]
def b := [false,false,true,true,false,true]
def c := [false,false,false,true,false,false,true,true,true,false,true,true]
def d := [false,false,false,true,true,false,true,true,true,false,false,true]

-- The full list of delays 0..5 contains every two-arm setting, with repetitions.
def pairMeter (w : List Bool) (p : Fin 6 × Fin 6) := meter w [p.1.val, p.2.val]
theorem pairsAgree (p : Fin 6 × Fin 6) : pairMeter a p = pairMeter b p := by
  have h : ∀ i j : Fin 6, meter a [i.val,j.val] = meter b [i.val,j.val] := by
    decide +kernel
  exact h p.1 p.2

theorem tripleWorks : meter a [0,1,3] = 1 ∧ meter b [0,1,3] = 0 := by decide +kernel

theorem notRecoveredBySoftware :
    ¬ ∃ f : (Fin 6 × Fin 6 → Nat) → Nat, ∀ w, meter w [0,1,3] = f (pairMeter w) :=
  fresh pairMeter (fun w => meter w [0,1,3]) a b pairsAgree
    (by dsimp; rw [tripleWorks.1, tripleWorks.2]; decide)

def threeMeter (w : List Bool) (p : Fin 12 × Fin 12 × Fin 12) :=
  meter w [p.1.val,p.2.1.val,p.2.2.val]

set_option maxHeartbeats 4000000 in
set_option maxRecDepth 10000 in
theorem triplesAgree (p : Fin 12 × Fin 12 × Fin 12) : threeMeter c p = threeMeter d p := by
  have h : ∀ i j k : Fin 12,
      meter c [i.val,j.val,k.val] = meter d [i.val,j.val,k.val] := by
    decide +kernel
  exact h p.1 p.2.1 p.2.2

theorem fourWorks : meter c [0,1,2,4] = 0 ∧ meter d [0,1,2,4] = 1 := by decide +kernel

theorem noThreeProtocol (tree : Protocol (Fin 12 × Fin 12 × Fin 12) Nat) :
    run threeMeter c tree = run threeMeter d tree :=
  oldBlind threeMeter c d triplesAgree tree

-- If the gap is at most two counts, a one-count error can prevent disambiguation.
theorem overlap (x y : Nat) (h : x ≤ y) (g : y ≤ x+2) :
    ∃ z, x ≤ z+1 ∧ z ≤ x+1 ∧ y ≤ z+1 ∧ z ≤ y+1 := by
  exact ⟨x+1, by omega⟩

theorem robust (x y z : Nat) (gap : x+2 < y)
    (near : z ≤ x+1) : ¬ y ≤ z+1 := by omega

#print axioms notRecoveredBySoftware
#print axioms noThreeProtocol
#print axioms fourWorks
#print axioms robust
end Invention
