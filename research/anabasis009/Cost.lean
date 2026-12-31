import Replay

namespace Necessity

-- Supplemental question from the essay. Can one implementation stand
-- in for another if the instrument measures elapsed steps as well?
private theorem rowCost {x y a t n : Nat}
    (tail : Exec afterRow x y ⟨1,a,y⟩ t n) (b : Nat) :
    Exec afterRow x y ⟨2,a,b⟩ (t + 2 + 2*b) (n+b) := by
  induction b with
  | zero =>
    rw [Nat.mul_zero]
    exact .go (u := ⟨4,a,0⟩) (d := 0) rfl (.go (d := 0) rfl tail)
  | succ b ih =>
    rw [Nat.mul_succ, ←Nat.add_assoc]
    exact .go (u := ⟨3,a,b⟩) (d := 0) rfl (.go (d := 1) rfl ih)

def cost (x y : Nat) := 2*(x*y) + 3*x + 1

theorem timed (x y : Nat) :
    Exec afterRow x y ⟨1,x,y⟩ (cost x y) (x*y) := by
  suffices ∀ a, Exec afterRow x y ⟨1,a,y⟩ (cost a y) (a*y) from this x
  intro a
  induction a with
  | zero =>
    simp only [cost,Nat.zero_mul,Nat.mul_zero,Nat.zero_add]
    exact .go (u := ⟨0,0,y⟩) (d := 0) rfl (.done rfl)
  | succ a ih =>
    have recCost : cost (a+1) y = cost a y + 2 + 2*y + 1 := by
      simp only [cost,Nat.succ_mul,Nat.mul_add]
      omega
    rw [recCost,Nat.succ_mul a y]
    exact .go (d := 0) rfl (rowCost ih y)

theorem timedMirror (x y : Nat) :
    Exec (afterRow.map flipOp) x y ⟨1,x,y⟩ (cost y x) (x*y) := by
  rw [Nat.mul_comm x y]
  exact flipExec (timed y x)

theorem slower (x y : Nat) (h : x < y) : cost x y < cost y x := by
  unfold cost
  rw [Nat.mul_comm y x]
  omega

end Necessity
