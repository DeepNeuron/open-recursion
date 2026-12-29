
namespace Apparatus.Release

def ratio (hits valid : Nat) := if valid == 0 then none else some (hits,valid)

theorem missing (h v : Nat) : ratio h v = none ↔ v = 0 := by simp [ratio]

-- Invalid responses cannot supply evidence for the primary comparison.
theorem stableDecision (m : Matrix) (a b c d e : Nat) :
    verdict {m with ii := a, iw := b, ir := c, wi := d, ri := e} = verdict m := by
  rfl

theorem reversal : ∃ m : Matrix, right m > left m ∧ verdict m = .refutes := by
  exact ⟨⟨0,0,192,0,0,0,0,1,191⟩, by decide⟩

abbrev Cell := List Nat
def size (ctrl : Bool) : Nat := if ctrl then 12 else 48
def valid (c : Cell) (ctrl : Bool) := c[if ctrl then 0 else 4]!
def hits (c : Cell) (ctrl : Bool) := c[if ctrl then 1 else 5]!

def side (cells : List Cell) (bit : Nat) (high ctrl : Bool) :=
  let selected := (List.range 16).filter fun i => ((i &&& bit) != 0) == high
  let n := 8 * size ctrl
  let v := (selected.map fun i => valid cells[i]! ctrl).sum
  let h := (selected.map fun i => hits cells[i]! ctrl).sum
  [n-v, v-h, h]

def fits (cells : List Cell) (bit : Nat) (ctrl : Bool) (m : Matrix) :=
  [m.ii+m.iw+m.ir, m.wi+m.ww+m.wr, left m] == side cells bit false ctrl &&
  [m.ii+m.wi+m.ri, m.iw+m.ww+m.rw, right m] == side cells bit true ctrl

def mapBound (c d joint : Cell) :=
  let fields := [3,9,10]
  (List.range 3).all fun j =>
    let a := c[fields[j]!]!
    let b := d[fields[j]!]!
    joint[j]! ≤ min a b && a+b ≤ 6+joint[j]!

end Apparatus.Release

namespace Apparatus.Release

-- On a binary question with the same code, equal correctness of two
-- valid replies forces equal labels. Invalid replies have no such guarantee.
theorem agree (x y gold : Bool) (h : (x == gold) = (y == gold)) : x = y := by
  cases x <;> cases y <;> cases gold <;> simp_all

theorem noDisagreement (m : Matrix) (h : m.wr + m.rw = 0) :
    paired m = m.ww + m.rr ∧ net (right m) (left m) = net m.ir m.ri := by
  rw [decompose]
  unfold paired net
  omega

end Apparatus.Release
