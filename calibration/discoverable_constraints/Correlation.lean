import Std

namespace Cave.Correlation

/-- Four equally weighted input pairs. Each end of a local deterministic
apparatus sees only its own setting. Fix all shared randomness first. -/
def win (x y a b : Bool) : Nat := if (a ^^ b) = (x && y) then 1 else 0

def score (f : Bool → Bool → Bool × Bool) : Nat :=
  let w := fun x y => win x y (f x y).1 (f x y).2
  w false false + w false true + w true false + w true true

def localPair (a b : Bool → Bool) := fun x y => (a x,b y)

theorem bound (a b : Bool → Bool) : score (localPair a b) ≤ 3 := by
  simp only [score,localPair]
  cases a false <;> cases a true <;> cases b false <;> cases b true <;> decide

theorem tight : score (localPair (fun _ => false) (fun _ => false)) = 3 := by decide

/-- If one controller sees both settings it can win all four. This is
a classical countermodel to an unconditional quantum inference. -/
theorem joint : score (fun x y => (false,x && y)) = 4 := by decide

end Cave.Correlation
#print axioms Cave.Correlation.bound
#print axioms Cave.Correlation.joint
