import Cycle

namespace Instrument

-- A common denominator allows any rational error bound r/u < 1.
-- k may order ties arbitrarily. z is in units of 1/u.
theorem belowOne (s : Scene) (lost : Edge × Bool) (k z : Edge × Bool → Nat)
    (r u : Nat) (small : r < u)
    (fits : ∀ p, p ≠ lost → u*level s p ≤ z p + r ∧ z p ≤ u*level s p + r)
    (sorted : ∀ i j, i ≠ lost → j ≠ lost → k i ≤ k j → z i ≤ z j) :
    Reports s lost k := by
  intro p q hp hq sep
  have a := (fits p hp).2
  have b := (fits q hq).1
  have c := sorted q p hq hp
  have d := Nat.mul_le_mul_left u (show level s p + 2 ≤ level s q by omega)
  rw [Nat.mul_add, Nat.mul_two] at d
  omega

-- Exploratory rescue. Unknown input inversions are expressed relative
-- to the first path. Two scenes seen through the same wiring share a mask.
def mix (x y : Scene) : Scene :=
  ⟨x.b ^^ y.b, x.c ^^ y.c, x.d ^^ y.d⟩

theorem cancelBit (x y m : Bool) : ((x ^^ m) ^^ (y ^^ m)) = (x ^^ y) := by
  cases x <;> cases y <;> cases m <;> decide

theorem cancel (x y m : Scene) : mix (mix x m) (mix y m) = mix x y := by
  unfold mix
  simp only [cancelBit]

-- Each snapshot may lose a different port. Even two alternative fixed
-- wiring explanations must agree on the change in relative signs.
theorem identifiableChange (a b c d m n : Scene) (l₁ l₂ : Edge × Bool)
    (k₁ k₂ : Edge × Bool → Nat)
    (ha : Reports (mix a m) l₁ k₁) (hb : Reports (mix b m) l₂ k₂)
    (hc : Reports (mix c n) l₁ k₁) (hd : Reports (mix d n) l₂ k₂) :
    mix a b = mix c d := by
  have h₁ := oneLoss _ _ _ _ ha hc
  have h₂ := oneLoss _ _ _ _ hb hd
  rw [← cancel a b m, ← cancel c d n, h₁, h₂]

#print axioms belowOne
#print axioms cancelBit
#print axioms cancel
#print axioms identifiableChange
end Instrument
