/- Structural and numerical checks in the kernel. Replay.lean computes the inputs
   using the Lean interpreter. The Boolean-cube argument is in PROOF.md. -/
namespace MediationBound

theorem orders (h k j : Nat) (odd : h%2 = 1) (large : 11 ≤ h)
    (cap : 6*h + k + 4*j ≤ 80) :
    (h = 11 ∧ ((k ≤ 2 ∧ j ≤ 3) ∨ (3 ≤ k ∧ k ≤ 6 ∧ j ≤ 2) ∨
    (7 ≤ k ∧ k ≤ 10 ∧ j ≤ 1) ∨ (11 ≤ k ∧ k ≤ 14 ∧ j = 0))) ∨
    (h = 13 ∧ k ≤ 2 ∧ j = 0) := by omega

/-- Integer version of the absolute-weight estimate at any fixed common scale. -/
theorem combine (rows : List (Int × Int)) (s : Int) (hs : 0 ≤ s)
    (box : ∀ r ∈ rows, -s ≤ r.2 ∧ r.2 ≤ s) :
    ((rows.map fun r : Int × Int => r.1*r.2).sum).natAbs ≤
      (rows.map fun r => r.1.natAbs).sum * s.natAbs := by
  induction rows with
  | nil => simp
  | cons r rs ih =>
    have h := box r (by simp)
    have h' : r.2.natAbs ≤ s.natAbs := by omega
    have tail := ih (fun t ht => box t (List.mem_cons_of_mem r ht))
    simp only [List.map_cons, List.sum_cons, Nat.add_mul]
    exact Nat.le_trans (Int.natAbs_add_le _ _)
      (Nat.add_le_add (by rw [Int.natAbs_mul]; exact Nat.mul_le_mul_left _ h') tail)

theorem rounding :
    269*(419+144*7*1290^3) < (10:Nat)^16 ∧
    10^48 % (1024*8^11) = (0:Nat) := by decide +kernel

/-- Quantities scaled by 10^48 and a common denominator D. Sign is unrestricted. -/
theorem excluded (signal measured light D : Int) (hd : 0 < D)
    (box : measured.natAbs < 509*10^45*D.natAbs)
    (small : light.natAbs < 3*10^44*D.natAbs)
    (replay : (signal - light - measured).natAbs < (10^30+10^16)*D.natAbs)
    (need : 524*10^45*D.natAbs < signal.natAbs) : False := by omega

theorem correlation :
    8658582*1000 + 1165217*510 + 12*16 < (9253000:Nat)*1000 ∧
    9253000 + 21*770 < (9269229:Nat) := by decide +kernel

end MediationBound
#print axioms MediationBound.correlation
#print axioms MediationBound.orders
#print axioms MediationBound.combine
#print axioms MediationBound.rounding
#print axioms MediationBound.excluded
