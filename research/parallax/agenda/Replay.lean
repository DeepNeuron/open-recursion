import Agenda
import Matching
import Coverage
import Attacks

namespace Replay

def indices := [0,1,2]
def code (i a : Nat) := i / 5^(2-a) % 5

def weak (x y : Nat) : Bool :=
  decide ((x-1) / 2 ≤ (y-1) / 2 ∧ (x-1) % 2 ≤ (y-1) % 2)

/-- Per world, flag the forced deletion and the two kinds of adverse rivals. -/
structure Blockers where
  ban : Bool
  strict : Nat
  anyLoss : Nat
  deriving Inhabited

def make (a i : Nat) : Blockers :=
  let x := code i a
  let rivals := indices.filter (· != a)
  let bits := fun (p : Nat → Bool) => ([0,1] : List Nat).foldl (fun m k =>
    let y := code i rivals[k]!
    if y != 0 && p y then m + 2^k else m) 0
  ⟨x == 0, bits (fun y => weak y x && !weak x y), bits (fun y => !weak x y)⟩

def verdict (x y : Blockers) (w r : Nat) :=
  let u := if w.testBit 0 then x else (⟨false,0,0⟩ : Blockers)
  let v := if w.testBit 1 then y else (⟨false,0,0⟩ : Blockers)
  if u.ban || v.ban then 0 else
    1 + 2 * ((u.strict ||| v.strict) &&& r == 0).toNat +
        4 * ((u.anyLoss ||| v.anyLoss) &&& r == 0).toNat

def row (g i : Nat) := (g >>> (3*i)) &&& 7
def size (m : Nat) := indices.foldl (fun n i => n + (m.testBit i).toNat) 0

def needed (g hidden : Nat) :=
  size (indices.foldl (fun m i => if hidden.testBit i then m else m ||| row g i) 0)

def residual (g p : Nat) :=
  (List.range 8).foldl (fun best h => if size h ≤ p then min best (needed g h) else best) 3

/-- Match or skip the next row. A mask records previously used columns. -/
def pack (g : Nat) : List Nat → Nat → Nat
  | [], _ => 0
  | i :: rest, used =>
    indices.foldl (fun best j =>
      if (row g i).testBit j && !(used.testBit j) then
        max best (1 + pack g rest (used ||| 2^j))
      else best) (pack g rest used)
end Replay
open Replay

def main (args : List String) : IO Unit := do
  if args == ["verdicts"] then
    for a in [:3] do
      let table := ((List.range 125).map (make a)).toArray
      for i in [:125] do
        for j in [:125] do
          let cells := [1,2,3].flatMap fun w =>
            (List.range 4).map fun r => toString (verdict table[i]! table[j]! w r)
          IO.println s!"{a} {i} {j} {String.intercalate " " cells}"
  else if args == ["budgets"] then
    for g in [:512] do
      let best := (List.range 4).foldl (fun x p => min x (p + residual g p)) 3
      let disjoint := pack g indices 0
      for p in [:4] do
        let req := residual g p
        for q in [:4] do
          IO.println s!"{g} {p} {q} {(decide (req ≤ q)).toNat} {best} {disjoint}"
  else throw (IO.userError "expected verdicts or budgets")
