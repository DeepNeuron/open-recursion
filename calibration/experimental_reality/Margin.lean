import Std
namespace Reality.Margin

structure V where
  x : Int
  y : Int
  z : Int
  deriving DecidableEq, Repr

def dot (a b : V) := a.x*b.x + a.y*b.y + a.z*b.z
def size (a : V) := a.x.natAbs + a.y.natAbs + a.z.natAbs
def cross (a b : V) : V :=
  ⟨a.y*b.z-a.z*b.y, a.z*b.x-a.x*b.z, a.x*b.y-a.y*b.x⟩

theorem normal (a b : V) : ∃ w, 0 < size w ∧ dot w a = 0 ∧ dot w b = 0 := by
  by_cases h : 0 < size (cross a b)
  · refine ⟨cross a b,h,?_,?_⟩ <;>
      simp only [cross,dot,Int.sub_mul,Int.mul_sub,Int.mul_assoc,Int.mul_left_comm,Int.mul_comm] <;> omega
  simp only [size,cross,Int.mul_comm] at h
  by_cases i : 0 < a.x.natAbs+a.y.natAbs
  · refine ⟨⟨a.y,-a.x,0⟩,?_,?_,?_⟩ <;>
      simp [size,dot,Int.mul_comm,Int.neg_mul,Int.mul_neg] <;> omega
  by_cases j : 0 < b.x.natAbs+b.y.natAbs
  · refine ⟨⟨b.y,-b.x,0⟩,?_,?_,?_⟩ <;>
      simp [size,dot,Int.mul_comm,Int.neg_mul,Int.mul_neg] <;> omega
  exact ⟨⟨1,0,0⟩,by decide,by simp [dot]; omega,by simp [dot]; omega⟩

def small (e : V) (k : Nat) :=
  e.x.natAbs ≤ k ∧ e.y.natAbs ≤ k ∧ e.z.natAbs ≤ k

theorem noise (w e : V) (k : Nat) (h : small e k) :
    (dot w e).natAbs ≤ size w * k := by
  have h₁ := Int.natAbs_add_le (w.x*e.x + w.y*e.y) (w.z*e.z)
  have h₂ := Int.natAbs_add_le (w.x*e.x) (w.y*e.y)
  have x := Nat.mul_le_mul_left w.x.natAbs h.1
  have y := Nat.mul_le_mul_left w.y.natAbs h.2.1
  have z := Nat.mul_le_mul_left w.z.natAbs h.2.2
  simp only [dot,size,Int.natAbs_mul,Nat.add_mul] at *
  omega

/-- Subtract two accounts of the same reading. The difference of the
two errors is bounded by twice the per-world, per-coordinate radius. -/
def hides (a b : V) (k : Nat) (p : V) :=
  ∃ (x u v : Int) (e : V), 14*k < x.natAbs ∧ small e (2*k) ∧
    x*p.x = u*a.x + v*b.x + e.x ∧
    x*p.y = u*a.y + v*b.y + e.y ∧
    x*p.z = u*a.z + v*b.z + e.z

def weak (w p : V) := 7*(dot w p).natAbs < size w

theorem suppress {a b w p : V} {k : Nat} (pos : 0 < size w)
    (wa : dot w a = 0) (wb : dot w b = 0) (h : hides a b k p) : weak w p := by
  obtain ⟨x,u,v,e,big,err,ex,ey,ez⟩ := h
  have eq : x*dot w p = u*dot w a + v*dot w b + dot w e := by
    unfold dot
    simp only [Int.mul_add]
    rw [Int.mul_left_comm x w.x,Int.mul_left_comm x w.y,Int.mul_left_comm x w.z,ex,ey,ez]
    simp only [Int.mul_add,Int.add_mul,Int.mul_assoc,Int.mul_left_comm,Int.mul_comm]
    omega
  rw [wa,wb] at eq
  simp only [Int.mul_zero,Int.zero_add] at eq
  have bound := noise w e (2*k) err
  rw [← eq,Int.natAbs_mul] at bound
  unfold weak
  apply Nat.lt_of_mul_lt_mul_left (a := x.natAbs)
  calc
    _ = 7 * (x.natAbs * (dot w p).natAbs) := by ac_rfl
    _ ≤ 7 * (size w * (2*k)) := Nat.mul_le_mul_left 7 bound
    _ = size w * (14*k) := by rw [show 14 = 7*2 from rfl]; ac_rfl
    _ < size w * x.natAbs := Nat.mul_lt_mul_of_pos_left big pos
    _ = _ := Nat.mul_comm _ _

def three (a b c d e : Prop) :=
  (a ∧ b ∧ c) ∨ (a ∧ b ∧ d) ∨ (a ∧ b ∧ e) ∨ (a ∧ c ∧ d) ∨
  (a ∧ c ∧ e) ∨ (a ∧ d ∧ e) ∨ (b ∧ c ∧ d) ∨ (b ∧ c ∧ e) ∨
  (b ∧ d ∧ e) ∨ (c ∧ d ∧ e)

def run (P : V → Prop) :=
  three (P ⟨0,0,1⟩) (P ⟨0,1,0⟩) (P ⟨1,0,1⟩) (P ⟨1,1,0⟩) (P ⟨1,-1,-1⟩)

set_option maxHeartbeats 2000000 in
theorem geometry (w : V) : ¬ run (weak w) := by
  simp [run,three,weak,dot,size]
  omega

theorem noisy_separation (a b : V) (k : Nat) : ¬ run (hides a b k) := by
  obtain ⟨w,pos,wa,wb⟩ := normal a b
  have imp (p) := suppress (p:=p) (k:=k) pos wa wb
  intro h
  apply geometry w
  unfold run three at h ⊢
  exact h.imp (And.imp (imp _) (And.imp (imp _) (imp _))) (by
    repeat' first | apply Or.imp | apply And.imp | apply imp)

end Reality.Margin
#print axioms Reality.Margin.noisy_separation
