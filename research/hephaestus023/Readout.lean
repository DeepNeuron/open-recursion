import Init

namespace Invention

inductive Label where
  | lo | mid | hi
  deriving DecidableEq

inductive Sensor where
  | zz | zo | oz | oo
  deriving DecidableEq

open Label Sensor

-- Count expectation, scaled by 16. One symbol is an ordered pair of bits.
def integrate (i : Label) (f : Sensor → Int) : Int :=
  match i with
  | lo  => 9*f zz + 3*f zo + 3*f oz + f oo
  | mid => 4*f zz + 4*f zo + 4*f oz + 4*f oo
  | hi  => f zz + 3*f zo + 3*f oz + 9*f oo

-- The columns of the inverse synthesized from the old calibration.
def decode (f : Label → Int) : Sensor → Int
  | zz => 3*f lo - 3*f mid + f hi
  | zo | oz => -2*f lo + 5*f mid - 2*f hi
  | oo => f lo - 3*f mid + 3*f hi

theorem recover (i : Label) (f : Label → Int) :
    integrate i (decode f) = 16 * f i := by
  cases i <;> simp only [integrate, decode] <;> omega

theorem scale16 (i : Label) (f : Sensor → Int) :
    integrate i (fun u => 16 * f u) = 16 * integrate i f := by
  cases i <;> simp only [integrate] <;> omega

def score (m : Label → Label → Int) (u : Sensor) : Sensor → Int :=
  decode (fun j => decode (fun i => m i j) u)

-- Two conditionally independent readings. Works for arbitrary integer payoffs.
theorem pairRecovery (i j : Label) (m : Label → Label → Int) :
    integrate i (fun u => integrate j (score m u)) = 256 * m i j := by
  simp only [score, recover, scale16]
  omega

def change (i j : Label) : Int := if i = j then 0 else 1

theorem primaryTable :
    [zz, zo, oz, oo].map (fun u => [zz, zo, oz, oo].map (score change u)) =
    [[-18,24,24,-14], [24,-32,-32,24], [24,-32,-32,24], [-14,24,24,-18]] := by
  decide

#print axioms recover
#print axioms scale16
#print axioms pairRecovery
#print axioms primaryTable
end Invention
