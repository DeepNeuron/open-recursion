namespace Ratio

/-- Unnormalized absolute weights. -/
def energy (w : List Nat) := (w.map fun x => x*x).sum

theorem weighted (w : List Nat) (m : Nat) (hm : ∀ x ∈ w, x ≤ m) :
    energy w ≤ m*w.sum := by
  induction w with
  | nil => simp [energy]
  | cons x xs ih =>
    have hx := hm x (by simp)
    have ht := ih (fun y hy => hm y (by simp [hy]))
    simp only [energy, List.map_cons, List.sum_cons, Nat.mul_add] at *
    exact Nat.add_le_add (Nat.mul_le_mul_right x hx) ht

/-- q is the denominator for the weights. Clear denominators in 2R ≥ 81. -/
theorem linearBound (w : List Nat) (m q : Nat)
    (hm : ∀ x ∈ w, x ≤ m) (box : w.sum ≤ q) :
    energy w * energy w ≤ (m*q)*(m*q) := by
  have h := Nat.le_trans (weighted w m hm) (Nat.mul_le_mul_left m box)
  exact Nat.mul_le_mul h h

/-- A gate depending on both inputs has nonzero mixed contrast. -/
theorem mixed (a b c d : Bool)
    (left : a ≠ c ∨ b ≠ d) (right : a ≠ b ∨ c ≠ d) :
    a.toNat + d.toNat ≠ b.toNat + c.toNat := by
  cases a <;> cases b <;> cases c <;> cases d <;> simp_all

/-- If V=v/q and maximum logical influence is m/q, then 2R ≥ 81 k. -/
theorem foldBound (v m q k : Nat) (box : v ≤ q) (poincare : v ≤ k*m) :
    k*(v*v) ≤ k*k*m*q := by
  have h := Nat.mul_le_mul_left k (Nat.mul_le_mul poincare box)
  simpa only [Nat.mul_assoc] using h

end Ratio
#print axioms Ratio.weighted
#print axioms Ratio.linearBound
#print axioms Ratio.mixed
#print axioms Ratio.foldBound
