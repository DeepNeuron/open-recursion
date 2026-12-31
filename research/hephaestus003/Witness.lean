import Invention
namespace Witness
open Invention
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000

-- One-based site numbers. The original syndrome never changes.
def route : List (Nat × Nat) := [(2,1),(3,1),(4,2),(6,2),(3,4),(7,4)]
def step (x : Nat) (g : Nat × Nat) :=
  if x.testBit (g.1 - 1) then x ^^^ 2^(g.2 - 1) else x
def panel := 11
def run (x : Nat) := route.foldl step x &&& panel
def toggle (x : Nat) := if x = 0 then 0 else 2^(x-1)
def corrections (s : Nat) :=
  parity 7 (toggle s) + 2*parity 42 (toggle s) + 8*parity 76 (toggle s)

-- For each clean observation the three corrected detectors agree.
theorem clean :
    (∀ a ∈ obs single, run a ^^^ corrections (syn a) = 0) ∧
    (∀ b ∈ obs doubles, run b ^^^ corrections (syn b) = panel) := by decide +kernel

-- An inserted target flip propagates by the remaining linear maps.
def afterFault (i : Nat) :=
  let g := route[i]!
  (route.drop (i+1)).foldl step (toggle g.2) &&& panel
def effects := [0,1,2,8] ++ (List.range 6).map afterFault
def majority (x : Nat) := decide (wt (x &&& panel) ≥ 2)

theorem tolerates :
    effects = [0,1,2,8,1,1,2,2,8,8] ∧
    (∀ e ∈ effects, majority e = false ∧ majority (panel ^^^ e) = true) ∧
    price panel + route.length = 13 := by decide +kernel

-- CNOT is linear even on an arbitrary propagated error vector.
theorem linear (g : Nat × Nat) (x y : Nat) :
    step (x ^^^ y) g = step x g ^^^ step y g := by
  apply Nat.eq_of_testBit_eq
  intro i
  unfold step
  rw [Nat.testBit_xor]
  cases h : x.testBit (g.1 - 1) <;> cases k : y.testBit (g.1 - 1) <;>
    simp only [Bool.false_xor, Bool.true_xor, Bool.not_true, Bool.not_false,
      if_true, Bool.false_eq_true, if_false, Nat.testBit_xor] <;>
    cases x.testBit i <;> cases y.testBit i <;> cases (2^(g.2-1) : Nat).testBit i <;> rfl

theorem linear_tail (gs : List (Nat × Nat)) (x e : Nat) :
    gs.foldl step (x ^^^ e) = gs.foldl step x ^^^ gs.foldl step e := by
  induction gs generalizing x e with
  | nil => rfl
  | cons g gs ih => simp only [List.foldl_cons, linear, ih]

-- Without preprocessing every cross-class difference must retain at
-- least three set bits. Check all panels against the eight differences.
theorem rawPrice :
    (masks.filter fun m => raw.all fun d => wt (m &&& d) ≥ 3) = [127] ∧
    price 127 = 25 := by decide +kernel

#print axioms clean
#print axioms tolerates
#print axioms linear_tail
#print axioms rawPrice
end Witness
