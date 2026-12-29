import Inputs
namespace Phase
open Inputs
set_option maxHeartbeats 30000000
set_option maxRecDepth 10000

def scale : Nat := 10^30
def ceiling (n d : Nat) := (n+d-1)/d
def valid (xs : List Nat) :=
  xs.eraseDups.length == xs.length && xs.all fun x => 0 < x && x ≤ 100

-- Absolute Lagrange numerator and denominator at zero.
def num (xs : List Nat) (x : Nat) :=
  (xs.filter (· != x)).foldl Nat.mul 1
def den (xs : List Nat) (x : Nat) :=
  ((xs.filter (· != x)).map fun y => x-y+(y-x)).foldl Nat.mul 1

def radii (xs : List Nat) (cap : Nat) : Bool :=
  let ys := xs.map fun r => r*r
  valid xs && (xs.map fun r =>
    ceiling (scale*100^39*num ys (r*r)) (r^39*den ys (r*r))).sum ≤ cap*scale

theorem radial :
    radii [100] 1 = true ∧ radii [100,97] 100 = true ∧
    radii [100,97,92] 5000 = true := by decide +kernel

def grid (j k a b : Nat) :=
  (List.range ((239-6*j-k)/4+1)).map fun i => a+b*i

def expense (j k a b : Nat) :=
  let xs := grid j k a b
  let cap := [1,100,5000][(239-6*j-k)/12]?.getD 0
  cap * (xs.map fun x =>
    ceiling (scale*100^(3*j)*num xs x)
      ((100+x)^(3*j-k)*(100-x)^k*den xs x)).sum

def check (j n limit : Nat) (rows : List (Nat × Nat)) : Bool :=
  let prices := rows.zipIdx.map fun ((a,b),k) => expense j k a b
  let low := (prices.take n).sum
  let high := ((prices.drop n).map fun p => p*p).sum
  rows.length == 240-6*j && n ≤ rows.length &&
    (rows.zipIdx.all fun ((a,b),k) =>
      let xs := grid j k a b
      valid xs && xs.all (· < 100) && (239-6*j-k)/12 ≤ 2 &&
      (k < n || (xs == [45] && 239-6*j-k < 4))) &&
    low < limit && high < (limit-low)^2

theorem order35 : check 35 26 (25*10^24) biases35 = true := by decide +kernel
theorem order37 : check 37 18 (10^18) biases37 = true := by decide +kernel
theorem order39 : check 39 6 (10^10) biases39 = true := by decide +kernel

theorem channel (j h k t u : Nat) (hj : 35 ≤ j)
    (hh : h = j+2*t) (hd : 6*h+k+4*u ≤ 239) :
    12*t+4*u ≤ 239-6*j-k ∧ t ≤ 2 ∧ h ≤ 39 := by omega

theorem leak13 :
    10^8*13^39*(1+12+144+1728) < 8*24^39 := by decide +kernel

end Phase
#print axioms Phase.radial
#print axioms Phase.order35
#print axioms Phase.order37
#print axioms Phase.order39
#print axioms Phase.channel
#print axioms Phase.leak13
