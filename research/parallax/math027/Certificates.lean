import Rows
namespace Routing
set_option maxRecDepth 16000
set_option maxHeartbeats 60000000

theorem degree_moments : witness candidate = true := by decide +kernel
theorem cubic_moments : witness cubic = true ∧
    (cubic.all fun (_,_,k,_) => k ≤ 3) = true := by decide +kernel
theorem nodes88 : normCheck cap88 = true := by decide +kernel
theorem nodesQuadratic : normCheck quadratic = true := by decide +kernel
theorem residuals88 : (terms 88 6).length = 115 ∧
    (terms 88 6).all (residual cap88 cap88Lam) = true := by decide +kernel
theorem residualsQuadratic : (terms 89 2).length = 88 ∧
    (terms 89 2).all (residual quadratic quadraticLam) = true := by decide +kernel

theorem margin : 13^3 * 2^12 * 1000^12 < (10:Nat)^44 ∧
    926 * 10^60 + 100 * 10^44 < (9261:Nat) * 10^59 ∧
    9269 * 441^21 * 10^8 < (1000:Int) * 441 * target := by decide +kernel

end Routing
#print axioms Routing.degree_moments
#print axioms Routing.cubic_moments
#print axioms Routing.nodes88
#print axioms Routing.nodesQuadratic
#print axioms Routing.residuals88
#print axioms Routing.residualsQuadratic
#print axioms Routing.margin
