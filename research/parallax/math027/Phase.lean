import Rows

namespace Routing
set_option maxRecDepth 16000
set_option maxHeartbeats 20000000

/-- Integer complex arithmetic. -/
def powers (x y : Int) : Nat → Int × Int
  | 0 => (1, 0)
  | k+1 =>
    let (a,b) := powers x y k
    (a*x-b*y, a*y+b*x)

def phaseRow (k j : Nat) : Bool :=
  let total := (samples.map fun (x,y,w,part,c) =>
    let (a,b) := powers x y k
    c * (if part == 0 then a else b) * (w:Int)^j).sum
  let units : Int := 10^(6*k+3*j)
  (total - (if j == 0 then 10^100 * units else 0)).natAbs < 10^10 * units.natAbs

theorem disks : samples.length = 32 ∧ (samples.all fun (x,y,w,part,_) =>
    3*w ≤ 1000 && part ≤ 1 &&
    (x.natAbs^2+y.natAbs^2)*(1000+w)^2 ≤ 10^12*(1000-w)^2) = true := by
  decide +kernel

theorem phaseRows : ((List.range 4).all fun j =>
    (List.range (14-4*j)).all fun k => phaseRow k j) = true := by decide +kernel

/-- Integer division rounds each positive summand up. -/
theorem phaseCost : ((samples.map fun (_,_,w,_,c) =>
    c.natAbs * 1000^33 / (1000+w)^33 + 1).sum) * 1000 < 504 * 10^100 := by
  decide +kernel

theorem leakage :
    32 * 33^39 < 128 * 32^39 ∧
    1000 * 13 * 129 * 4^39 < 3^39 * 2^39 ∧
    129 * 10^8 < 2^39 ∧
    441^11 * 4^11 * (1+1323)^3 < 10^48 ∧
    1001*504*10^90 + 10^6*10^48 < 505*1000*10^90 ∧
    8659*10^5+1166*505*100+12 < (9269:Nat)*10^5 := by decide +kernel

def kw (x : Int) : Nat → Int × Int
  | 0 => (1,0)
  | j+1 =>
    let (v,u) := kw x j
    ((x*v-(442-j : Nat)*u)/(j+1:Int),v)

def choose : Nat → Nat
  | 0 => 1
  | j+1 => choose j * (441-j)/(j+1)

def weights : List (Int × Int) :=
  [(65,47003712488004547534285393399655),
   (193,-3231507603612050409844745284815),
   (303,910630950657030001839869465400),
   (389,-290403004486730964909223590656),
   (441,64714937759076837955848317856)]

def denom : Nat := 5947968347117153041666295488512
def gain (j : Nat) : Nat :=
  ((weights.map fun (x,y) => y * (kw x j).1).sum).natAbs * 2^(j-1)

theorem gains :
    1000*(weights.map fun p => p.2.natAbs).sum < 8659*denom ∧
    1000 * gain 11 < 1166 * denom * choose 11 ∧
    gain 13 < 12 * denom * choose 13 := by decide +kernel

/-- The two-sided degree budgets for 11 and 13 signed factors. -/
theorem phaseBudget (m k j : Nat) (hm : m ≥ 11) (odd : m%2 = 1)
    (cap : 6*m+k+4*j ≤ 79) :
    (m = 11 ∧ k+4*j ≤ 13) ∨ (m = 13 ∧ k ≤ 1 ∧ j = 0) := by omega

end Routing
#print axioms Routing.disks
#print axioms Routing.phaseRows
#print axioms Routing.phaseCost
#print axioms Routing.leakage
#print axioms Routing.gains
#print axioms Routing.phaseBudget
