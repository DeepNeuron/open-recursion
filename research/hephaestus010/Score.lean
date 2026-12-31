import Std

namespace Score

-- Pattern indices in report order. Use a direct rule, independent of
-- Python's alphabet canonicalization. Inputs x and z are distinct.
def code (x z a b : Nat) : Nat :=
  if a == x && b == z then 1
  else if a == b then (if a == x || a == z then 0 else 5)
  else if a == x || b == z then 2
  else if a == z && b == x then 3
  else if a == z || b == x then 4
  else 6

def pairs := (List.range 8).flatMap fun x =>
  ((List.range 8).filter fun z => x != z).map fun z => (x,z)
abbrev Map8 := Nat → Nat
def histogram (fs : List (Map8 × Map8)) :=
  let codes := fs.flatMap fun (f,g) => pairs.map fun (x,z) => code x z (f x) (g z)
  (List.range 7).map fun i => (codes.filter (· == i)).length

def zero : Map8 := fun _ => 0
def left : Map8 := fun x => if x < 4 then 0 else x
def right : Map8 := fun x => if x < 4 then x else 0
def separate (w : Map8) : List (Map8 × Map8) := [(id,id),(id,w),(zero,id),(zero,w)]

set_option maxRecDepth 4096
set_option maxHeartbeats 2000000

-- One representative per symmetry class of replacement values.
theorem rows :
    histogram [(id,id),(zero,zero)] = [14,56,0,0,0,42,0] ∧
    histogram [(left,left),(right,right)] = [14,32,48,0,0,18,0] ∧
    histogram (separate zero) = [28,70,84,0,0,42,0] ∧
    histogram (separate (fun _ => 1)) = [14,71,96,1,12,0,30] := by decide +kernel

-- Scores in thirds. The two independent rows both cancel.
theorem witness :
    (14*(-3) + 56*3 + 42*3 : Int) = 3*84 ∧
    (14*(-3) + 32*3 + 48*(-3) + 18*3 : Int) = -3*12 ∧
    (28*(-3) + 70*3 + 84*(-3) + 42*3 : Int) = 0 ∧
    (14*(-3) + 71*3 + 96*(-3) + 3 + 12*2 + 30*3 : Int) = 0 := by decide

-- Denominator d. Only the point-mass neutrality condition is needed
-- to upper-bound detection of the partial mechanism.
theorem ceiling (a b c f d : Int)
    (neutral : 28*a + 70*b + 84*c + 42*f = 0)
    (ha : -d ≤ a) (hc : -d ≤ c) (hf : f ≤ d) :
    -(14*a + 32*b + 48*c + 18*f) ≤ 12*d := by omega

-- For independent maps both expected scores are zero. Mixing with
-- any positive shared mass preserves the opposite signs.
theorem signs (shared : Int) (hs : 0 < shared) :
    0 < 84*shared ∧ -12*shared < 0 := by omega

def fact : Nat → Nat
  | 0 => 1
  | n+1 => (n+1)*fact n

def cdf (a b : Nat) : Nat → Nat
  | 0 => b^59
  | k+1 => cdf a b k + (fact 59 / (fact (k+1)*fact (58-k))) * a^(k+1)*b^(58-k)

-- 35 positive votes in 59. At zero sharing even a global device
-- is classified partial with probability greater than 90%.
theorem fixed :
    20 * cdf 11 5 34 < 16^59 ∧
    19 * 112^59 < 20 * cdf 53 59 34 ∧
    9 * 2^59 < 10 * cdf 1 1 34 := by decide +kernel

-- With fixed y,w and one uniform repeated input, there are 14
-- disagreements out of 32 if y=w and 22 otherwise.
def mismatches (w : Map8) :=
  ((separate w).flatMap fun (f,g) =>
    (List.range 8).filter fun x => f x != g x).length

theorem guard :
    mismatches zero = 14 ∧ mismatches (fun _ => 1) = 22 ∧
    20*25^13 < 32^13 ∧ 32^12 < 20*25^12 := by decide +kernel

end Score

#print axioms Score.rows
#print axioms Score.witness
#print axioms Score.ceiling
#print axioms Score.signs
#print axioms Score.fixed
#print axioms Score.guard
