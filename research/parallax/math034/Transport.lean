import SunData
namespace Resonance
open Data
set_option maxRecDepth 30000
set_option maxHeartbeats 80000000

/-- The cubic extrapolation evaluates every power of the bias parameter. -/
def samples : List (Int × Int) := [(0,-1771),(1,5544),(2,-5796),(3,2024)]
theorem bias :
    ([0,1,2,3].all fun j =>
      (samples.map fun (i,c) => c*i^j).sum == (24:Int)^j) = true ∧
    10^8 * (samples.map fun (i,c) => c.natAbs*(24+i.natAbs)^39).sum <
      66*48^39 := by decide +kernel

def monic (n : Nat) (s : Int) : Nat → Int × Int
  | 0 => (1,0)
  | j+1 =>
    let (a,b) := monic n s j
    (s*a - (j:Int)*(n+1-j : Nat)*b,a)

def integral (n : Nat) (w : List (Int × Int)) (j : Nat) :=
  (w.map fun (x,c) => c * (monic n x j).1).sum

def evaluate (s : Int) :=
  (poly.map fun (x,c) =>
    let factors : List Int := Data.poly.map fun (a : Int × Int) => if x == a.1 then 1 else s*s-a.1*a.1
    c*s*factors.foldl Int.mul 1).sum

def valid (n gap d : Nat) (w : List (Int × Int)) : Bool :=
  d > 0 && w.all (fun (x,_) => x.natAbs ≤ n && x.natAbs % 2 == n % 2) &&
    ([1,3,5,7,9,11].all fun j =>
      integral n w j == (if j == 1 then (n*d : Nat) else 0 : Int)) &&
    4096*(integral n w 13).natAbs < 3*d*((List.range 13).map fun i => n-i).foldl Nat.mul 1 &&
    if n == 353 then
      (1000:Int)*(w.map fun (x,c) => c*evaluate x).sum > 9270*d*denom
    else 10^8*(w.map fun (_,c) => c.natAbs).sum + (198 + 100*gap)*d < 926922900*d

theorem signal :
    rules.map (fun (m,g,_,_) => (m,g)) =
      [(44,3413420),(40,2555070),(20,385920),(12,30750),(11,0)] ∧
    (rules.all fun (m,g,d,w) => valid (441-8*m) g d w) = true := by decide +kernel

theorem control :
    denom > 0 ∧ poly.length = 6 ∧
    ((List.range 177).all fun i => (evaluate (2*(i:Int)+1)).natAbs ≤ denom) = true :=
  by decide +kernel

/-- Hamming distance one from a fixed residual set of size t. -/
def ways (m k t : Nat) := if k+1 = t then t else if t+1 = k then m-t else 0
def fact (k : Nat) := ((List.range k).map Nat.succ).foldl Nat.mul 1

def probability (m : Nat) : Bool :=
  6 ≤ 3*m && 3*m-2 ≤ 3*m && ((List.range 12).all fun i =>
    let k := i+2
    (List.range (14-k)).all fun t =>
      k > m || t > m || m * ways m k t * fact k * fact (m-k) ≤ 3 * fact m)

theorem averaging :
    probability 44 = true ∧ probability 8 = true ∧
    (50063:Nat)*3000 < 3413420*44 ∧ (6813:Nat)*3000 < 2555070*8 := by decide +kernel

/-- One color for every odd multiplicity. -/
def parity : List Nat → List Nat
  | [] => []
  | x::xs =>
    let r := parity xs
    if x ∈ r then r.erase x else x::r

abbrev Terms := List (List Nat × Int)
def slope (c : Nat → Nat) (ts : Terms) :=
  (ts.map fun (s,w) => if (parity (s.map c)).length = 1 then w else 0).sum
def original (ts : Terms) := (ts.map fun (s,w) => if s.length = 1 then w else 0).sum
def correction (c : Nat → Nat) (ts : Terms) :=
  (ts.map fun (s,w) => if s.length ≠ 1 ∧ (parity (s.map c)).length = 1 then w else 0).sum

theorem leakage (c : Nat → Nat) (ts : Terms) :
    slope c ts = original ts + correction c ts := by
  induction ts with
  | nil => rfl
  | cons t ts ih =>
    obtain ⟨s,w⟩ := t
    simp only [slope, original, correction, List.map_cons, List.sum_cons] at *
    rw [ih]
    by_cases h : s.length = 1
    · obtain ⟨x,rfl⟩ := List.length_eq_one_iff.mp h
      simp [parity]
      <;> omega
    · simp [h]
      <;> omega

end Resonance
#print axioms Resonance.bias
#print axioms Resonance.signal
#print axioms Resonance.control
#print axioms Resonance.averaging
#print axioms Resonance.leakage

namespace Resonance
open Data
set_option maxRecDepth 30000
set_option maxHeartbeats 100000000

abbrev Quad := Int × Int
abbrev Point := Quad × Quad
def plus (u v : Quad) : Quad := (u.1+v.1,u.2+v.2)
def minus (u v : Quad) : Quad := (u.1-v.1,u.2-v.2)
def golden (u : Quad) : Quad := (u.2,u.1+u.2)
def times (u v : Quad) : Quad :=
  (u.1*v.1+u.2*v.2,u.1*v.2+u.2*v.1+u.2*v.2)

def positive (a b : Int) : Bool :=
  let t := 2*a+b
  if b ≥ 0 then t > 0 || t*t < 5*b*b else t > 0 && t*t > 5*b*b

def turn (p : Point) : Point :=
  (minus (minus (0,0) p.1) (golden p.2), golden (plus p.1 p.2))

def apart (i j r bound : Nat) : Bool :=
  let (s,x) := pts[i]?.getD (0,(0,0),(0,0))
  let (t,y) := pts[j]?.getD (0,(0,0),(0,0))
  let z := if r == 1 then turn y else turn (turn y)
  let u := minus x.1 z.1
  let v := minus x.2 z.2
  let (a,b) := plus (plus (times u u) (times v v)) (golden (times u v))
  (if bound == 759 then i == j else s/10 != t/10) &&
    positive (10000*a-9*(bound:Int)^2) (10000*b)

def covers (m : Nat) (g : List (List Nat)) : Bool :=
  g.flatten.length == m && g.flatten.eraseDups.length == m &&
  g.flatten.all fun i => 44-m ≤ i && i < 44

def five (g : List Nat) (d : Nat) : Bool :=
  g.length == 5 && (List.range 5).all fun i =>
    [1,2].all fun r => apart (g[i]?.getD 44) (g[(i+r)%5]?.getD 44) r d

def octets (g : List (List Nat)) : Bool :=
  g.length == 5 && (g.all fun a => a.length == 8) && (List.range 5).all fun i =>
    [1,2].all fun r => (g[i]?.getD []).all fun x =>
      (g[(i+r)%5]?.getD []).all fun y => apart x y r 443

theorem scales :
    pts.length = 44 ∧ (pts.map Prod.fst).eraseDups.length = 44 ∧
    covers 40 bands40 = true ∧ octets bands40 = true ∧
    covers 20 bands20 = true ∧ (bands20.all fun g => five g 631) = true ∧
    bands12 = ((List.range 12).map fun i => List.replicate 5 (i+32)) ∧
    (bands12.all fun g => five g 759) = true := by decide +kernel

end Resonance
#print axioms Resonance.scales

namespace Resonance
open Data
theorem cutoff : valid 350 0 den350 rule350 = true := by decide +kernel

/-- A class needing t extra colors costs at least choose(t+1,2) conflicts.
These three supporting lines also hold after summing over classes. -/
theorem lines (t : Nat) (h : t ≤ 4) :
    let e := t*(t+1)/2
    t ≤ e ∧ 2*t ≤ e+1 ∧ 3*t ≤ e+3 := by
  match t with
  | 0 | 1 | 2 | 3 | 4 => decide
  | n+5 => omega

def feasible (n groups extra conflicts : Nat) : Prop :=
  351 ≤ n+extra ∧ extra ≤ conflicts ∧ 2*extra ≤ conflicts+groups ∧
    3*extra ≤ conflicts+3*groups

theorem edgeBounds (t e : Nat) :
    (feasible 89 88 t e → 22968 ≤ 44*e) ∧
    (feasible 121 80 t e → 3600 ≤ 8*e) ∧
    (feasible 281 40 t e → 100 ≤ e) ∧
    (feasible 345 24 t e → 6 ≤ e) := by
  unfold feasible
  omega
end Resonance
#print axioms Resonance.cutoff
#print axioms Resonance.lines
#print axioms Resonance.edgeBounds
