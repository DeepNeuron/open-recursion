/- Finite certificate for the MATH-026B five-node obstruction.
   Positive and negative terms are kept apart to use kernel Nat arithmetic. -/
namespace FloorNumbers
set_option maxRecDepth 9000
set_option maxHeartbeats 8000000

def layers : List (Nat × Nat) :=
  ((List.range 221).foldl (fun (s : Nat × List (Nat × Nat)) i =>
    (s.1*(441-i)/(i+1), (441-2*i,s.1) :: s.2)) (1, [])).2

def mass (j : Nat) : Nat := (layers.map fun p => p.2*p.1^j).sum

def den : Nat := 5947968347117153041666295488512
def pos (j : Nat) : Nat :=
  47003712488004547534285393399655*65^j +
  910630950657030001839869465400*303^j +
  64714937759076837955848317856*441^j
def neg (j : Nat) : Nat :=
  3231507603612050409844745284815*193^j +
  290403004486730964909223590656*389^j

def fall : Nat := (List.range 11).foldl (fun p i => p * (441-i)) 1

theorem odd_weights :
    mass 0 = 2^440 ∧
    [1,3,5,7,9].all (fun j =>
      den * mass (j+1) + neg j * 2^440 == pos j * 2^440) = true := by
  decide +kernel

def gap : Nat := pos 11 * 2^440 - (neg 11 * 2^440 + den * mass 12)
theorem necessary :
    0 < gap ∧ 1000 * ((pos 0 + neg 0) * 2^440 * fall + 512 * gap) <
      9269 * den * 2^440 * fall := by decide +kernel

/-- Coefficients of z^k w^j satisfy k+4j ≤ 11. -/
theorem budgets :
    (List.range 12).all (fun k => (List.range 12).all (fun j =>
      decide (k+4*j ≤ 11 → j ≤ 2 ∧ (1 ≤ j → k ≤ 7) ∧ (2 ≤ j → k ≤ 3)))) = true := by
  decide +kernel

/-- The three triangle bounds, over the common denominator 60^33 * 2^8. -/
def a : Nat := 45^33
def b : Nat := 42^33
def c : Nat := 40^33
theorem physical_cap :
    8 * (2^8 * 2^11 * a + 7 * 5^7 * (a+b) + 2^8 * 3^3 * (9*a+21*b+12*c)) <
      3 * 60^33 * 2^8 := by decide +kernel

theorem split_cap :
    8 * 11^11 * 8^3 < 3 * 16^11 * 3^3 ∧
    (∀ k : Fin 12, 7*11 + 2*k.val ≤ 84 → k.val ≤ 3) ∧
    (∀ k : Fin 12, 8*11 + k.val ≤ 91 → k.val ≤ 3) := by decide +kernel

end FloorNumbers
#print axioms FloorNumbers.odd_weights
#print axioms FloorNumbers.necessary
#print axioms FloorNumbers.budgets
#print axioms FloorNumbers.physical_cap
#print axioms FloorNumbers.split_cap
