import Agency
open Agency
namespace Radius
set_option maxRecDepth 8192
set_option maxHeartbeats 12000000
-- Exploratory follow-up. Each different choice fails at least one
-- of the following 11 law instances, a subset found after measurement.
def testSet := [145,190,361,295,524,403,394,149,522,266,511]
def base : Nat := 2573822310
def twice (i j : Nat) := (base ^^^ (2^i)) ^^^ (2^j)
def separates (i j : Nat) : Bool :=
  if i == j then twice i j == base
  else testSet.any (fun q => !(law (twice i j) q))
theorem reference_exact : Canary.run (packed base) 33 0 Canary.a₀ Canary.b₀ = 934043862 := by
  decide +kernel
theorem all_laws : (checks base).length = 576 := by decide +kernel
theorem single_fails : ∀ i : Fin 32,
    ((31 :: testSet).any (fun q => !(law (base ^^^ (2^i.val)) q))) = true := by
  decide +kernel
theorem unique_return : ∀ i j : Fin 32, separates i.val j.val = true := by
  decide +kernel
#print axioms reference_exact
#print axioms all_laws
#print axioms single_fails
#print axioms unique_return
end Radius
