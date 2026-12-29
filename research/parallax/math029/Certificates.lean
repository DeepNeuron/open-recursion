import Tables
namespace Joint
open Transport Routing
set_option maxRecDepth 24000
set_option maxHeartbeats 60000000

theorem partitions : cover outer 13 14 = true ∧ cover high 11 14 = true ∧
    cover low 3 10 = true := by decide +kernel

theorem expensive : outer.all validRule = true ∧
    10000*(outer.map budgetCost).sum < 3833*scale := by decide +kernel

theorem upper : high.all validRule = true ∧
    10000*(high.map budgetCost).sum < 4727*scale := by decide +kernel

theorem lower : low.all validRule = true ∧
    10000*(low.map budgetCost).sum < 405*scale := by decide +kernel

theorem tension :
    (outer[1]?.map Prod.fst) = some [[2,4,5,0],[2,5,4,0]] ∧
    1000*budgetCost (outer[1]?.getD ([],[],none)) < 69*scale ∧
    25 * fall 11 * 3^9 * 11^11 > 4 * 8^11 * 441^11 * 2^2 * 4^4 * 5^5 ∧
    2*40 > (69:Nat) := by decide +kernel

theorem margins : 3833+1407 = (5240:Nat) ∧ 4727+513 = (5240:Nat) ∧
    4727 + 405 + 3 + 100 < (5240:Nat) := by decide +kernel
end Joint
#print axioms Joint.partitions
#print axioms Joint.expensive
#print axioms Joint.upper
#print axioms Joint.lower
#print axioms Joint.tension
#print axioms Joint.margins
