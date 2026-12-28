import Inputs
namespace Adaptive
open Inputs
set_option maxRecDepth 30000
set_option maxHeartbeats 150000000

def monic (n : Nat) (s : Int) : Nat → Int × Int
  | 0 => (1,0)
  | j+1 =>
    let (a,b) := monic n s j
    (s*a - (j:Int)*(n+1-j : Nat)*b,a)

def valid (lo n d : Nat) (w : List (Int × Int)) : Bool :=
  let falling := ((List.range 13).map fun i => n-i).foldl Nat.mul 1
  1 ≤ lo && lo ≤ n && 13 ≤ n && n ≤ 441 && 0 < d &&
    w.all (fun (x,_) => x.natAbs ≤ n && x.natAbs%2 == n%2) &&
    1000000*(w.map fun (_,c) => c.natAbs).sum ≤ (7650500 + 4615*lo)*d &&
    ([1,3,5,7,9,11,13].all fun j =>
      let v := (w.map fun (x,c) => c * (monic n x j).1).sum
      if j == 13 then 40960*v == -(27:Int)*falling*d
      else v == (if j == 1 then (n*d : Nat) else 0 : Int))

def cover (start : Nat) : List (Nat × Nat × Nat × List (Int × Int)) → Bool
  | [] => start == 442
  | (lo,n,d,w)::rest => start == lo && valid lo n d w && cover (n+1) rest

theorem commonSlope : cover 1 rules = true := by decide +kernel

/-- Weighted sums in units of 10^-9. B and Q use the same denominator N.
    The functional is B - 27/10 Q and C is the sum of color counts. -/
theorem meanBound (N B Q C k : Int)
    (hN : 0 < N) (hb : (9269229000-21020000*k)*N < B)
    (hq : Q ≤ 80*N)
    (h : 10*B-27*Q ≤ 10*(7650500000*N+4615000*C))
    (hk : 0 ≤ k*N) :
    (35075*N-456*(k*N)) < 100*C := by
  rw [Int.sub_mul, Int.mul_assoc] at hb
  omega

/-- A critical subgraph has at least chi*(chi-1)/2 edges. -/
theorem tangent (c e : Int) (h : c*(c-1) ≤ 2*e) :
    350*c ≤ e + 61425 := by
  have hp : 0 ≤ (c-350)*(c-351) := by
    by_cases h1 : 351 ≤ c
    · exact Int.mul_nonneg (by omega) (by omega)
    · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  simp only [Int.sub_mul, Int.mul_sub] at hp h
  omega

end Adaptive
#print axioms Adaptive.commonSlope
#print axioms Adaptive.meanBound
#print axioms Adaptive.tangent

namespace Adaptive

/-- Scaled counting implications. The matched pairs in different rows may
share vertices but no edge. Nonedges in a row can be given common colors. -/
theorem countBounds (N C E X Y Z : Int)
    (hc : 35075*N < 100*C)
    (he : 350*C ≤ E + 61425*N)
    (hx : 4*C ≤ (4*441-372)*N+X)
    (hy : 16*C ≤ (16*441-1699)*N+Y)
    (hz : 11*C ≤ (11*441-1135)*N+Z) :
    122675*N < 2*E ∧ 11*N < X ∧ 255*N < Y ∧ 569*N < 4*Z := by omega

theorem probes (N C X : Int) (hc : (35075-456*6)*N < 100*C)
    (hx : C ≤ (441-118)*N+X) : 39*N < 100*X := by omega

/-- Four times the tree output, with masks in x,y,u,v,s,t order. -/
def tree : List (Nat × Int) :=
  [(3,2),(12,2),(21,1),(25,1),(22,-1),(26,-1),(37,-1),(41,1),(38,-1),(42,1)]

def coeff (k : Nat) := ((tree.filter fun a => a.1 == k).map Prod.snd).sum
def weight (k : Nat) := ((List.range 6).filter fun i => k.testBit i).length

theorem treeFlag :
    (tree.map Prod.fst).eraseDups.length = 10 ∧
    (tree.all fun (k,_) =>
      (weight k == 2 || weight k == 3) &&
      coeff (k ^^^ 15) == (if weight k == 2 then coeff k else -coeff k)) = true ∧
    weight 15 = 4 ∧ weight 3 = 2 ∧ weight 21 = 3 ∧
    coeff 3 = 2 ∧ coeff 21 = 1 := by decide +kernel

/-- Switch values are ±1. The added branch term carries the external flag. -/
theorem select (f x y : Int) (hf : f = 1 ∨ f = -1) :
    x+y+f*(x-y) = 2*(if f = 1 then x else y) := by
  rcases hf with h|h <;> subst f <;> simp <;> omega

def bits (r : Nat) := ((List.range 4).filter fun i => r.testBit i).length
def own (r : Nat) := 5*9 + 4*8 + bits r
def outside (r : Nat) := 9*9 + 4*bits r

theorem switchCost :
    ((List.range 16).all fun r => own r ≤ 81 && outside r ≤ 97) = true ∧
    own 15 = 81 ∧ outside 15 = 97 ∧
    (List.range 16).map (fun k => (81-66-k)/4) =
      [3,3,3,3,2,2,2,2,1,1,1,1,0,0,0,0] := by decide +kernel

theorem budget (k j : Nat) (h : 66+k+4*j ≤ 81) :
    k ≤ 15 ∧ j ≤ 3 ∧ (12 ≤ k → j = 0) := by omega

end Adaptive
#print axioms Adaptive.countBounds
#print axioms Adaptive.probes
#print axioms Adaptive.treeFlag
#print axioms Adaptive.select
#print axioms Adaptive.switchCost
#print axioms Adaptive.budget
