import Humility

namespace Humility.Grid

-- Distance to the next representable value in quarter units. At the
-- power of two the spacing doubles. The attempted increment is three.
def spacing (remaining : Nat) : Nat := if remaining = 0 then 8 else 4

def rises (remaining : Nat) : Bool := decide (spacing remaining - 3 < 3)

def remaining (n : Nat) : Nat → Nat
  | 0 => n
  | i+1 =>
    let r := remaining n i
    if rises r then r-1 else r

theorem distance (n i : Nat) : remaining n i = n-i := by
  induction i with
  | zero => rfl
  | succ i ih =>
    simp only [remaining, ih]
    by_cases h : n-i = 0 <;> simp [rises, spacing, h] <;> omega

def reply (n : Nat) : Trace := fun i => rises (remaining n i)

theorem toCap (n : Nat) : reply n = cap n := by
  funext i
  unfold reply
  rw [distance]
  by_cases h : n-i = 0
  · have he : ¬ i < n := by omega
    simp [cap, rises, spacing, h, he]
  · have he : i < n := by omega
    simp [cap, rises, spacing, h, he]

theorem forecast (n k : Nat) (h : k ≤ n) :
    moves k (reply n) ∧ firstStop n (reply n) ∧ progress (reply n) ∧
    ¬realizes k (reply n) ∧ realizes (n+1) (reply n) := by
  rw [toCap]
  have seen : moves k (cap n) := fun i hi => (capStop n).1 i (by omega)
  exact ⟨seen, capStop n, capProgress n, warning k _ seen (capProgress n),
    capFits n _ (by omega)⟩

end Humility.Grid
