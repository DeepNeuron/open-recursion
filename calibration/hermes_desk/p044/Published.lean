import Std
namespace Published

def cell (xs : List (List Nat)) (i j : Nat) :=
  ((xs[i]?).getD [])[j]?.getD 0

def r := cell paths
def v := cell curves

def armOK (i : Nat) : Bool :=
  let base := r 0 0
  let won := r i 0
  let gain := r i 1
  let loss := r i 2
  let supplied := r i 6
  let steps := r i 7
  let reads := (steps + supplied - 216) / 2
  let fees := r i 9
  won + loss == base + gain && base + gain ≤ 54 && gain ≤ won &&
  r i 3 ≤ min gain (r i 4) && r i 4 ≤ won && r i 5 ≤ 18 &&
  supplied == (if i == 0 then 0 else if i == 5 then 108 else 54) &&
  steps + supplied == 216 + 2 * reads && won ≤ reads && reads ≤ 54 &&
  reads ≤ fees && fees ≤ 3 * reads && (fees-reads)%2 == 0 &&
  steps ≤ r i 8 && r i 8 ≤ tokens

def curveOK (i : Nat) : Bool :=
  let size := v i 0
  let a := v i 1
  let b := v i 2
  let c := v i 3
  let d := v i 4
  let extra := a + b + (if i < 3 then 0 else c)
  let missed := (size-d) + (if i < 3 then size-c else 0)
  size ≤ 36 && [a,b,c,d,v i 10].all (· ≤ size) &&
  size == v (i/3*3) 0 && v i 10 == v (i/3*3) 10 &&
  a + v i 8 == d + v i 9 && v i 6 + v i 7 ≤ size &&
  v i 5 == extra + missed && v i 15 + d == size &&
  ((List.range 5).map fun j => v i (11+j)).sum == size

def supported := r 3 1 > r 3 2 && r 3 3 > 0
def distance (i : Nat) := v i 5 + v (i+3) 5

theorem accounting : paths.length = 6 ∧ curves.length = 6 ∧
    (List.range 6).all armOK = true ∧ (List.range 6).all curveOK = true ∧
    1296 ≤ calls ∧ calls ≤ 3168 ∧ calls ≤ tokens := by native_decide

theorem measured : calls = 1700 ∧ tokens = 148873 ∧
    (List.range 6).map (fun i => r i 0) = [9, 9, 9, 9, 22, 31] ∧
    r 3 1 = 0 ∧ r 3 2 = 0 ∧ r 3 3 = 0 ∧
    (List.range 3).map distance = [67, 66, 70] := by native_decide

theorem decision : supported = false := by native_decide
end Published
