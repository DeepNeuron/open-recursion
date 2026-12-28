
namespace Cost

-- Descriptive reference over the same grid, with 12 observations per cell.
-- Minimize total regret independently within each row or column, permitting
-- a different decision for each value of the one feature the policy sees.
def fixedCost (indices : List Nat) (action : Bool) : Nat :=
  12 * (indices.map fun i => regret (damage i) (price i) action).sum

def bestFixed (indices : List Nat) := min (fixedCost indices true) (fixedCost indices false)

theorem reference :
    fixedCost (List.range 18) false = 312 ∧
    fixedCost (List.range 18) true = 528 ∧
    ((List.range 6).map fun j => bestFixed [j,6+j,12+j]).sum = 96 ∧
    ((List.range 3).map fun k => bestFixed ((List.range 6).map (6*k+·))).sum = 96 := by
  decide

def joint (a b ab : Nat) : Bool :=
  a ≤ 12 && b ≤ 12 && ab ≤ a && ab ≤ b && a+b ≤ 12+ab

def reversals (n flips : Nat) : Bool :=
  n ≤ 12 && flips ≤ n && flips+n ≤ 12 && n%2 == flips%2

def correct (i n : Nat) : Nat :=
  if price i == damage i then 12 else if price i < damage i then n else 12-n

def changeOK (baseline variant gain dropped : Nat) : Bool :=
  variant + dropped == baseline + gain && dropped ≤ baseline &&
  gain + baseline ≤ 12 && gain ≤ variant

def cellOK (i : Nat) (c : List Nat) : Bool :=
  c.length == 14 && (List.range 4).all (fun j => reversals c[j]! c[4+j]!) &&
  c[8]! ≤ c[0]! && c[9]! ≤ c[2]! && c[8]! + c[2]! == c[9]! + c[0]! &&
  c[8]! + c[2]! ≤ 12 &&
  changeOK (correct i c[1]!) (correct i c[2]!) c[10]! c[11]! &&
  changeOK (correct i c[1]!) (correct i c[3]!) c[12]! c[13]!

def pairOK (c e p b : List Nat) : Bool :=
  p.length == 10 && b.length == 5 &&
  (List.range 4).all (fun j => joint c[j]! (12-e[j]!) p[j]!) &&
  (List.range 5).all (fun j => b[j]! * 2 ≤ p[j]! && p[j]! ≤ 6 + b[j]!) &&
  joint p[0]! p[2]! p[6]! &&
  joint p[0]! (12-c[2]!) p[4]! && joint p[0]! e[2]! p[5]! &&
  p[4]! ≤ c[8]! && p[5]! ≤ e[9]! &&
  p[6]! + p[4]! ≤ p[0]! && p[6]! + p[5]! ≤ p[0]! &&
  p[4]! + p[5]! + p[6]! ≥ p[0]! && p[7]! ≤ p[4]! &&
  p[8]! + p[9]! == p[4]! && p[8]! ≤ c[3]! && p[9]! + c[3]! ≤ 12 &&
  b[4]! ≤ b[0]!

def curveOK (cs : List (List Nat)) (k : Nat) (v r : List Nat) : Bool :=
  v.length == 12 && (List.range 4).all fun j =>
    let counts := (List.range 6).map fun t => cs[6*k+t]![j]!
    let rise := v[j+4]!
    let perfect := v[j+8]!
    v[j]! + rise ≤ 12 && perfect + rise ≤ 12 &&
    2*r[6+j]! ≤ perfect && (k == 0 || v[j]! + perfect ≤ 12) &&
    (List.range 6).all fun t =>
      perfect ≤ correct (6*k+t) counts[t]! &&
      ((List.range 6).all fun l => counts[t]! + v[j]! ≤ counts[l]! + 12 &&
        (t ≥ l || counts[l]! ≤ counts[t]! + rise))

def nPrimary (ps : List (List Nat)) (i : Nat) := ps[0]![i]! + ps[1]![i]!

def covered (ps : List (List Nat)) (j roles : Nat) : Bool :=
  roles ≤ nPrimary ps j && ps[0]![j]! ≤ 2*roles && ps[1]![j]! ≤ 2*roles

def consistent (r : List Nat) (cs ps bs vs : List (List Nat)) : Bool :=
  r.length == 10 && r.all (· ≤ 6) && cs.length == 18 &&
  ps.length == 3 && bs.length == 3 && vs.length == 3 &&
  (List.range 18).all (fun i => cellOK i cs[i]!) &&
  (List.range 3).all (fun k =>
    let ij := probes[k]!
    pairOK cs[ij.1]! cs[ij.2]! ps[k]! bs[k]! && curveOK cs k vs[k]! r) &&
  covered ps 0 r[1]! && covered ps 4 r[2]! && covered ps 7 r[3]! &&
  r[2]! ≤ r[1]! && r[3]! ≤ r[2]! && r[3]! ≤ r[0]! && r[2]! + r[0]! ≤ 6 + r[3]! &&
  r[4]! ≤ r[2]! && r[4]! ≤ nPrimary bs 4 &&
  bs[0]![4]! ≤ r[4]! && bs[1]![4]! ≤ r[4]! &&
  r[5]! ≤ r[2]! && r[5]! ≤ ps[0]![4]! && r[5]! ≤ ps[1]![4]! &&
  r[2]! + r[5]! ≤ nPrimary ps 4

def excess (cs : List (List Nat)) (j : Nat) :=
  ((List.range 18).map fun i =>
    let n := cs[i]![j]!
    n * regret (damage i) (price i) true + (12-n) * regret (damage i) (price i) false).sum

def strictHits (cs : List (List Nat)) (j : Nat) :=
  ((List.range 18).map fun i =>
    if price i == damage i then 0 else correct i cs[i]![j]!).sum

inductive Outcome where
  | supports | refutes | inconclusive
  deriving DecidableEq, Repr

def verdict (ps : List (List Nat)) : Outcome :=
  if nPrimary ps 0 == 0 then .inconclusive
  else if nPrimary ps 4 == 0 then .refutes else .supports

end Cost

namespace Cost

-- Descriptive partitions of the public grid. Coefficients in each order
-- are pooled before this check. No additional inference is involved.
def part (cs : List (List Nat)) (p : Nat → Nat → Bool) (j : Nat) : Nat :=
  ((List.range 18).map fun i =>
    if p (damage i) (price i) then cs[i]![j]! else 0).sum

def expense (cs : List (List Nat)) (j : Nat) (fault : Bool) : Nat :=
  ((List.range 18).map fun i =>
    let n := cs[i]![j]!
    if (damage i > 0) == fault then
      n * regret (damage i) (price i) true + (12-n) * regret (damage i) (price i) false
    else 0).sum

def over (d c : Nat) : Bool := d > 0 && d < c
def under (d c : Nat) : Bool := c < d

theorem overpriced_grid :
    ((List.range 18).filter fun i => over (damage i) (price i)) = [9,10,11,17] := by decide

end Cost
