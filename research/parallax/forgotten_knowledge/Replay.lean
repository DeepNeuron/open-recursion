import Value

namespace Forgotten

/-- Refine the eight cases by each anonymous mark without looking at a target. -/
def refineBy : List Nat → List Nat → List Nat
  | [], xs => [xs.length]
  | m :: ms, xs =>
    let groups := xs.partition (fun i => m.testBit i)
    refineBy ms groups.1 ++ refineBy ms groups.2

def shape (ms : List Nat) := refineBy ms (List.range 8)

def saved (ms : List Nat) := gain (shape ms) 4

def surviving (ms : List Nat) :=
  (ms.map (fun m => saved (ms.erase m))).foldl min (saved ms)

def profitable (ms : List Nat) : Prop := ms.length < 2 * surviving ms

set_option maxRecDepth 4000 in
theorem partners :
    saved [15] = 0 ∧ saved [23] = 0 ∧ saved [15,23] = 2 ∧
    saved [15,51] = 0 := by decide

set_option maxRecDepth 4000 in
theorem robust :
    surviving [15,23,27] = 2 ∧ saved [15,23,27] = 2 ∧
    saved [15] = 0 ∧ saved [23] = 0 ∧ saved [27] = 0 := by decide

set_option maxRecDepth 4000 in
theorem fragile :
    saved [15,51,85] = 4 ∧ surviving [15,51,85] = 0 ∧
    saved [15,51] = 0 ∧ saved [15,85] = 0 ∧ saved [51,85] = 0 := by decide

theorem paid : profitable [15,23,27] ∧ ¬ profitable [15,51,85] := by
  unfold profitable
  rw [robust.1, fragile.2.1]
  decide

theorem price (ms : List Nat) (p : Nat) (h : (shape ms).sum = 2*p) :
    ms.length < 2 * gain (shape ms) p ↔ ms.length < oddCount (shape ms) := by
  rw [balanced _ _ h]

theorem constant_future (ns : List Nat) : gain ns 0 = 0 := by simp [gain]
theorem free_recoding : saved [1] = 1 ∧ saved [15] = 0 := by decide

def marks := (List.range 128).filter fun m =>
  ((List.range 7).filter fun i => m.testBit i).length == 4

def emit (ms : List Nat) : IO Unit := do
  let ns := shape ms
  let row := ms ++ (List.range 5).map (worst ns) ++ [saved ms, surviving ms]
  IO.println (String.intercalate " " (row.map toString))

end Forgotten

open Forgotten

def main : IO Unit := do
  emit []
  for i in marks do emit [i]
  for i in marks do
    for j in marks do
      if i < j then emit [i,j]
  for i in marks do
    for j in marks do
      if i < j then
        for k in marks do
          if j < k then emit [i,j,k]
