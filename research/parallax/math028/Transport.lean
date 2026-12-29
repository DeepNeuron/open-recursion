import Grids

namespace Transport
open Routing
set_option maxRecDepth 12000
set_option maxHeartbeats 50000000

theorem budget (m k j : Nat) (hm : m ≥ 11) (odd : m%2 = 1)
    (cap : 6*m+k+4*j ≤ 80) :
    (m = 11 ∧ k+4*j ≤ 14) ∨ (m = 13 ∧ k ≤ 2 ∧ j = 0) := by omega

def orders (row : List Entry) := row.map fun e => e.1

def weight (r : List Nat) : Nat :=
  match r with
  | [_,b,c,d] => b+2*c+3*d
  | _ => 0

def valid (row : List Entry) : Bool :=
  row.length == 4 && (orders row).sum == 11 &&
  13 ≤ weight (orders row) && weight (orders row) ≤ 14 &&
  (row.map fun e => e.2.1).sum == 441 &&
  row.all fun (r,n,xs) =>
    xs.length == r+1 && xs.eraseDups.length == r+1 &&
    xs.all fun x => x.natAbs ≤ n && x.natAbs%2 == n%2

def profiles : List (List Nat) :=
  (List.range 12).flatMap fun a =>
    (List.range (12-a)).flatMap fun b =>
      ((List.range (12-a-b)).map fun c => [a,b,c,11-a-b-c]).filter fun r =>
        13 ≤ weight r && weight r ≤ 14

theorem coverage : grids.length = 39 ∧ grids.all valid = true ∧
    profiles.length = 39 ∧
    (profiles.all fun r => (grids.map orders).contains r) = true := by decide +kernel

def times (l : List Nat) := l.foldl Nat.mul 1

/-- Upper sum for the absolute leading-coefficient functional times 10^40. -/
def norm (xs : List Int) : Nat :=
  (xs.map fun x =>
    let d := times (xs.map fun y => if x == y then 1 else (x-y).natAbs)
    10^40 / d + 1).sum

def cost (row : List Entry) : Nat :=
  let factors := (row.zip [1,3,3,1]).map fun (e,p) => (p : Nat)^e.1 * norm e.2.2
  fall 11 * times factors

def scale : Nat := 1024 * 8^11 * 10^160

theorem mass :
    1000 * (grids.map cost).sum < 481 * scale ∧
    1000 * ((grids.filter fun r => weight (orders r) == 14).map cost).sum < 284 * scale ∧
    1000 * ((grids.filter fun r => orders r == [2,5,3,1]).map cost).sum < 72 * scale := by
  decide +kernel

theorem signal :
    10^6 * (weights.map fun p => p.2.natAbs).sum < 8658582 * denom ∧
    10^6 * gain 11 < 1165217 * denom * choose 11 ∧
    (9269229 : Int) * 441^21 * 10^8 < 10^6 * 441 * target ∧
    8321 * 10^9 < 16 * 2^39 ∧
    8658582*1000 + 1165217*524 + 12*16 < (9269229:Nat)*1000 ∧
    43+481 = (524:Nat) := by decide +kernel

theorem leakage28 :
    32^2 * 33^39 < 4096 * 32^39 ∧
    1 + 128 + 2*4096 = 8321 ∧
    1000 * 13 * 8321 * 4^39 < 15 * 3^39 * 2^39 ∧
    1015*504*10^42 + 10^6 < (512:Nat)*1000*10^42 := by decide +kernel

/-- Only (11,0,1) can have a T factor at order 11. -/
def leading : Int :=
  (cubic.map fun (i,j,k,c) =>
    if i+j == 11 then (11:Int)^k*c else 0).sum

def numerator : Nat := leading.natAbs * fall 11
def denominator : Nat := 2^21 * 441^21 * 10^8

theorem top :
    witness cubic = true ∧
    (cubic.all fun (i,j,k,_) => i+j != 11 || k == 0 || (i == 11 && k == 1)) = true ∧
    leading < 0 ∧
    614 * denominator < 1000 * numerator ∧
    1000 * numerator < 615 * denominator := by decide +kernel

def falling (n r : Nat) := times ((List.range r).map fun i => n-i)
def atPeak : List (Nat × Nat) := [(80,2),(201,5),(120,3),(40,1)]
def ampNum := numerator * 8^11 * times (atPeak.map fun (n,r) => falling n r)
def ampDen := denominator * fall 11 * 3^8

theorem control :
    (atPeak.map Prod.fst).sum = 441 ∧ (atPeak.map Prod.snd) = [2,5,3,1] ∧
    6*11 + weight [2,5,3,1] = 80 ∧
    (atPeak.all fun (n,r) => n > r && atPeak.all fun (m,s) =>
      (n+1)*(m-s) ≤ m*(n+1-r)) = true ∧
    987*ampDen < 1000*ampNum ∧ 1000*ampNum < 989*ampDen ∧
    (9:Int) * 441^21 * 10^8 < 441*target := by decide +kernel

def defect (j : Nat) : Nat :=
  let k := 14-4*j
  let obs := (samples.map fun (x,y,w,part,c) =>
    let z := powers x y k
    c * (if part == 0 then z.1 else z.2) * (w:Int)^j).sum
  let unit : Int := 10^(100+6*k+3*j)
  ((if j == 0 then unit else 0) - obs).natAbs * 1000 / unit.natAbs + 1

theorem boundary :
    (List.range 4).map defect = [561,148,40,11] ∧
    512*1000+561*21 < (524:Nat)*1000 := by decide +kernel

end Transport
#print axioms Transport.boundary
#print axioms Transport.budget
#print axioms Transport.coverage
#print axioms Transport.mass
#print axioms Transport.signal
#print axioms Transport.leakage28
#print axioms Transport.top
#print axioms Transport.control
