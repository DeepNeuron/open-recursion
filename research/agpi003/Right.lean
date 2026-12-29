import Std

namespace AGPI003
structure Law where
  a : Int
  b : Int
  c : Int
  deriving DecidableEq, Repr

def g (p : Law) (d : Int) := p.a + d^2*p.b + d^4*p.c
def box (p : Law) := 0 ≤ p.a ∧ p.a ≤ 90 ∧ 0 ≤ p.b ∧ p.b ≤ 90 ∧ 0 ≤ p.c ∧ p.c ≤ 90
def linear : Law := ⟨45,0,0⟩

theorem extrapolate (p : Law) :
    2*g p 4 = 7*g p 1 - 14*g p 2 + 9*g p 3 := by
  simp [g]
  omega

theorem identify (p q : Law)
    (h : g p 1 = g q 1) (i : g p 2 = g q 2) (j : g p 3 = g q 3) : p = q := by
  cases p; cases q
  simp [g] at *
  omega

theorem shape (a b : Int) :
    g ⟨a,0,0⟩ 4 = g ⟨a,0,0⟩ 1 ∧
    g ⟨0,0,b⟩ 4 = 256*g ⟨0,0,b⟩ 1 := by
  simp [g]

theorem cubic (a b : Int) :
    g ⟨a,b,0⟩ 4 = 5*g ⟨a,b,0⟩ 2 - 4*g ⟨a,b,0⟩ 1 := by
  simp [g]
  omega

theorem two_positive (p : Law) (hb : box p)
    (i : g p 1 = g linear 1) (j : g p 2 = g linear 2) : p = linear := by
  cases p
  simp [box,g,linear] at *
  omega

def SingleTrap (d : Int) (q : Law) :=
  box q ∧ q.c = 0 ∧ g linear d = g q d ∧ g linear 4 ≠ g q 4

theorem every_single_fails :
    SingleTrap 1 ⟨44,1,0⟩ ∧ SingleTrap 2 ⟨41,1,0⟩ ∧ SingleTrap 3 ⟨36,1,0⟩ := by
  unfold SingleTrap box
  decide

def Trap (p q : Law) (i j : Int) :=
  g p i = g q i ∧ g p j = g q j ∧ g p 4 ≠ g q 4

-- Same central law on every branch prevents an adaptive two-query strategy.
def center : Law := ⟨45,45,45⟩
theorem every_pair_fails :
    box center ∧
    (box ⟨49,40,46⟩ ∧ Trap center ⟨49,40,46⟩ 1 2) ∧
    (box ⟨54,35,46⟩ ∧ Trap center ⟨54,35,46⟩ 1 3) ∧
    (box ⟨81,32,46⟩ ∧ Trap center ⟨81,32,46⟩ 2 3) := by
  unfold Trap box
  decide

theorem permutation_tie : Trap ⟨2,6,1⟩ ⟨6,1,2⟩ 1 2 := by
  unfold Trap
  decide

theorem signed_rivals :
    Trap linear ⟨49,-5,1⟩ 1 2 ∧ Trap linear ⟨54,-10,1⟩ 1 3 ∧
    Trap linear ⟨81,-13,1⟩ 2 3 := by
  unfold Trap
  decide

-- Scaled rational bounds. For z=d² take x=n*z, y=n*z².
-- Tangents y ≥ 2tx - t²n follow from the square at t=2,3,4.
theorem signed_derivatives (n x y : Int) (hn : n > 0)
    (hx : 0 ≤ x) (hy : y ≤ 256*n)
    (t2 : 4*x - 4*n ≤ y) (t3 : 6*x - 9*n ≤ y) (t4 : 8*x - 16*n ≤ y) :
    let bound := fun u : Int => 0 < u ∧ u ≤ (15*8192)*n
    bound (49*n-15*x+5*y) ∧ bound (54*n-30*x+5*y) ∧ bound (81*n-39*x+5*y) := by
  dsimp
  omega

-- Quantization. Two admissible laws seen through the same three readings
-- with errors ≤1 have coefficient differences constrained by divisibility.
def Close (x y : Int) : Prop := x ≤ y+2 ∧ y ≤ x+2

theorem lattice (p q : Law)
    (u : Close (g p 1) (g q 1)) (v : Close (g p 2) (g q 2))
    (w : Close (g p 3) (g q 3)) :
    p.b = q.b ∧ p.c = q.c ∧ Close (g p 4) (g q 4) := by
  simp [g,Close] at *
  have h : p.b+13*p.c = q.b+13*q.c := by omega
  have k : p.c = q.c := by omega
  omega

-- Rounding to two successive spacings recovers B,C exactly. Division
-- on Int is Euclidean, so these shifts also work for negative inputs.
def decode (u v w : Int) :=
  let h := (w-v+2)/5
  let c := (3*h-(v-u)+12)/24
  let b := h-13*c
  u+15*b+255*c

theorem robust (p : Law) (u v w : Int)
    (h1 : g p 1 - 1 ≤ u ∧ u ≤ g p 1 + 1)
    (h2 : g p 2 - 1 ≤ v ∧ v ≤ g p 2 + 1)
    (h3 : g p 3 - 1 ≤ w ∧ w ≤ g p 3 + 1) :
    decode u v w - g p 4 = u - g p 1 := by
  simp [g] at *
  have first : (w-v+2)/5 = p.b+13*p.c := by omega
  unfold decode
  rw [first]
  dsimp
  have second : (3*(p.b+13*p.c)-(v-u)+12)/24 = p.c := by omega
  rw [second]
  omega

theorem tight_integer :
    let p : Law := ⟨44,0,0⟩
    let q : Law := ⟨46,0,0⟩
    box p ∧ box q ∧
    (∀ d : Int, g p d + 1 = 45 ∧ g q d - 1 = 45) ∧ g q 4 - g p 4 = 2 := by
  simp [g,box]

-- Twice the error of raw interpolation, even on integer-valued data.
theorem raw_bound (x y z : Int) (hx : -1 ≤ x ∧ x ≤ 1)
    (hy : -1 ≤ y ∧ y ≤ 1) (hz : -1 ≤ z ∧ z ≤ 1) :
    -30 ≤ 7*x-14*y+9*z ∧ 7*x-14*y+9*z ≤ 30 := by omega

-- For continuous coefficients, scale *all* gains by 15 to represent
-- two rational laws with the same midpoint reports at radius 1.
theorem rational_witness :
    let p : Law := ⟨12,65,43⟩
    let q : Law := ⟨78,25,47⟩
    box p ∧ box q ∧ g q 1 - g p 1 = 30 ∧ g q 2 - g p 2 = -30 ∧
    g q 3 - g p 3 = 30 ∧ g q 4 - g p 4 = 450 := by
  unfold box
  decide

-- Independent linear edge conductances. Any unmeasured edge can change
-- the total while leaving all measured edges unchanged.
abbrev Edge := Fin 4
def total (a : Edge → Int) := a 0+a 1+a 2+a 3
def spike (i j : Edge) : Int := if i=j then 1 else 0
theorem edge_lower (seen : List Edge) (i : Edge) (h : i ∉ seen) :
    (∀ j ∈ seen, spike i j = 0) ∧ total (spike i) ≠ total (fun _ => 0) := by
  constructor
  · intro j hj
    have ne : i ≠ j := fun eq => h (eq.symm ▸ hj)
    simp [spike,ne]
  · exact (show ∀ k, total (spike k) ≠ total (fun _ => 0) by decide) i

theorem homogeneous (a : Int) : total (fun _ => a) = 4*a := by
  dsimp [total]
  omega

#print axioms extrapolate
#print axioms identify
#print axioms shape
#print axioms cubic
#print axioms two_positive
#print axioms every_single_fails
#print axioms every_pair_fails
#print axioms permutation_tie
#print axioms signed_rivals
#print axioms signed_derivatives
#print axioms robust
#print axioms lattice
#print axioms tight_integer
#print axioms raw_bound
#print axioms rational_witness
#print axioms edge_lower
#print axioms homogeneous
end AGPI003
