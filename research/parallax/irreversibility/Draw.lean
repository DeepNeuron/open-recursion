import Std

/- Replay of one logged law, with independently specified labels.
   The two readings have the same minority count. Multiply by two.
   Each line of the score is (total gross regret, reads, total net). -/
namespace Draw

def law : List Nat := [0,0,1,0,1,1,0,1,0,1,0,0,1,1,1,0]
def hs := List.range 16
def route (h : Nat) := h / 8
def option (h : Nat) := 2 * route h + (h / 4 + h / 2) % 2

def score (label : Nat → Nat) (labels rent : Nat) (vault : Bool) :
    Nat × Nat × Int :=
  let lines := (List.range labels).map fun z =>
    let cell := hs.filter fun h => label h == z
    let n := cell.length
    let p := (cell.map fun h => law[h]!).sum
    let cost := 2 * min (16*n) (min (32*p) (32*(n-p)))
    if vault && decide (cost > 10*n) then (0,2*n) else (cost,0)
  let loss := (lines.map Prod.fst).sum
  let reads := (lines.map Prod.snd).sum
  (loss, reads, 512 - (loss : Int) - 32 * (rent : Int) - 5 * (reads : Int))

set_option maxRecDepth 4096 in
set_option maxHeartbeats 2000000 in
theorem replay :
    law.length = 16 ∧ law.sum = 8 ∧
    score id 16 12 false = (0,0,128) ∧
    score route 2 3 false = (512,0,-96) ∧
    score option 4 6 false = (384,0,-64) ∧
    score route 2 6 true = (0,32,160) ∧
    score (fun h => h / 4) 4 6 false = (256,0,64) := by decide

#print axioms replay
end Draw
