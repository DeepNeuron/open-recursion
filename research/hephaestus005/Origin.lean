import Invention

namespace Origin
open Invention
set_option maxRecDepth 8192
set_option maxHeartbeats 8000000

-- One-based sites. Each gate adds its control to every listed target
-- simultaneously. Wire 8 and wire 9 are initialized to zero.
abbrev Op := Nat × List Nat
def layers : List (List Op) := [
  [(1,[8,9])],
  [(2,[8,9])],
  [(3,[9,2]),(4,[8,1])],
  [(5,[3,9]),(6,[8,4]),(2,[1])],
  [(7,[3,5]),(9,[4]),(6,[1])],
  [(3,[8]),(7,[4]),(5,[1])]]
def route := layers.flatten
def splitRoute : List Op := route.flatMap fun g => g.2.map fun t => (g.1, [t])
def reads := [8,4,1]
def bit (i : Nat) := 2^(i-1)
def mask (xs : List Nat) := (xs.map bit).sum
def step (x : Nat) (g : Op) :=
  if x.testBit (g.1-1) then x ^^^ mask g.2 else x
def panel := mask reads
def readout (gs : List Op) (x : Nat) := panel &&& gs.foldl step x
def wires (g : Op) := g.1 :: g.2

theorem layout :
    layers.length = 6 ∧ (∀ l ∈ layers, (l.flatMap wires).Nodup) ∧
    reads.Nodup ∧ (route.map fun g => g.2.length).sum + 2 + price panel + 2 = 28 ∧
    panel = 137 := by decide +kernel

-- A = odd = all three bits high. B = even = all low.
theorem clean :
    (∀ a ∈ obs single, readout route a = panel) ∧
    (∀ b ∈ obs doubles, readout route b = 0) ∧
    (∀ y ∈ masks, readout route y = readout splitRoute y) := by decide +kernel

theorem linear (x y : Nat) (g : Op) :
    step (x ^^^ y) g = step x g ^^^ step y g := by
  apply Nat.eq_of_testBit_eq
  intro i
  unfold step
  rw [Nat.testBit_xor]
  cases h : x.testBit (g.1-1) <;> cases k : y.testBit (g.1-1) <;>
    simp only [Bool.false_xor, Bool.true_xor, Bool.not_true, Bool.not_false,
      if_true, Bool.false_eq_true, if_false, Nat.testBit_xor] <;>
    cases x.testBit i <;> cases y.testBit i <;> cases (mask g.2).testBit i <;> rfl

theorem suffix (gs : List Op) (x e : Nat) :
    gs.foldl step (x ^^^ e) = gs.foldl step x ^^^ gs.foldl step e := by
  induction gs generalizing x e with
  | nil => rfl
  | cons g gs ih => simp only [List.foldl_cons, linear, ih]

theorem propagate (gs : List Op) (x e : Nat) :
    readout gs (x ^^^ e) = readout gs x ^^^ readout gs e := by
  unfold readout
  rw [suffix, Nat.and_xor_distrib_left]

-- Singletons, unordered pairs, and optionally the one forbidden triple.
def errors (g : Op) (wide : Bool) :=
  let ws := wires g
  ws.map bit ++ (ws.flatMap fun i =>
    (ws.filter (i < ·)).map fun j => bit i ||| bit j) ++
    (if wide && ws.length == 3 then [mask ws] else [])

def effects (gs : List Op) (wide : Bool) :=
  ([8,9].map fun i => readout gs (bit i)) ++ reads.map bit ++
    (List.range gs.length).flatMap fun k =>
      (errors gs[k]! wide).map fun e => readout (gs.drop (k+1)) e

def tally (es : List Nat) := (es.length, es.count 0, es.count panel)
def alarm (z : Nat) := z != 0 && z != panel

theorem safe :
    tally (effects route false) = (65,6,0) ∧
    (∀ e ∈ effects route false, e = 0 ∨ (alarm e = true ∧ alarm (panel ^^^ e) = true)) := by
  decide +kernel

theorem failure :
    tally (effects splitRoute false) = (65,6,7) ∧
    tally (effects route true) = (72,6,7) ∧
    (obs single).length + (obs doubles).length = 224 := by decide +kernel

#print axioms layout
#print axioms clean
#print axioms propagate
#print axioms safe
#print axioms failure
end Origin
