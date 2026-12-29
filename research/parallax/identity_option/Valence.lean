import Std

namespace Valence

/-- Base coordinates return to their origin. Two label permutations
are applied along the outward edges and their inverses on return. -/
def a : Nat → Nat | 0 => 1 | 1 => 0 | n => n
def b : Nat → Nat | 1 => 2 | 2 => 1 | n => n
def transport (curved : Bool) (z : Nat) :=
  let r := if curved then b else a
  r (a (r (a z)))

theorem loops : transport true 0 = 1 ∧ transport false 0 = 0 := by decide

def gate (curved response hidden : Bool) : Prop :=
  transport curved 0 ≠ 0 ∧ response ≠ false ∧ response ≠ hidden

/-- Pay to flip absence to presence, or presence to absence. The cost
is expressed in the same units as the value of presence. -/
def pay (v cost : Int) (present live : Bool) : Prop :=
  live = true ∧ cost < (if present then -v else v)

def positive (v c : Int) := pay v c false true ∧ ¬ pay v c true true
def negative (v c : Int) := pay v c true true ∧ ¬ pay v c false true

theorem signed_thresholds (v c : Int) (hc : 0 < c) :
    (positive v c ↔ c < v) ∧ (negative v c ↔ v < -c) ∧
    ((¬ positive v c ∧ ¬ negative v c) ↔ -c ≤ v ∧ v ≤ c) := by
  simp [positive, negative, pay]
  omega

theorem sham (v c : Int) (p : Bool) : ¬ pay v c p false := by
  simp [pay]

/-- Same transport and same pair of prediction failures, three preferences. -/
theorem ambiguity : gate true true false ∧ positive 2 1 ∧ negative (-2) 1 ∧
    (¬ positive 0 1 ∧ ¬ negative 0 1) := by
  simp [gate, transport, a, b, positive, negative, pay]

theorem predicted : ¬ gate false false false ∧ positive 2 1 := by
  simp [gate, positive, pay]

/-- An observationally identical pair on the loop can disagree under reset.
One preference depends on the transported label, the other is fixed. -/
def coupled (z : Nat) : Int := if z = 1 then 2 else 0
def fixed (_ : Nat) : Int := 2

theorem reset_needed :
    coupled (transport true 0) = fixed (transport true 0) ∧
    ¬ positive (coupled 0) 1 ∧ positive (fixed 0) 1 := by
  simp [transport, a, b, coupled, fixed, positive, pay]

def reverseLoop (z : Nat) := a (b (a (b z)))
def signedValue (z : Nat) : Int := if z = 1 then 2 else if z = 2 then -2 else 0
def probe (z : Nat) : Bool := z != 0

/-- An unsigned probe of loop change collapses opposite orientations. -/
theorem orientation :
    probe (transport true 0) = probe (reverseLoop 0) ∧
    positive (signedValue (transport true 0)) 1 ∧
    negative (signedValue (reverseLoop 0)) 1 := by
  simp [probe, transport, reverseLoop, signedValue, a, b, positive, negative, pay]

/-- Three distinct signed responses cannot all factor through one bit.
Assumes no further side channel or fresh observation of the transported label. -/
theorem one_bit_insufficient (m : Nat → Bool) (d : Bool → Int) :
    ¬ (d (m 0) = 0 ∧ d (m 1) = 2 ∧ d (m 2) = -2) := by
  cases h : m 0 <;> cases i : m 1 <;> cases j : m 2 <;> omega

/-- No unrestricted hidden-state null can be ruled out by a deterministic
response function on histories alone. -/
theorem history_predictor {History : Type} (r : History → Bool) :
    ∃ (latent : History → History) (predict : History → Bool),
      ∀ h, predict (latent h) = r h := by
  exact ⟨id, r, fun _ => rfl⟩

#print axioms orientation
#print axioms one_bit_insufficient
#print axioms history_predictor
#print axioms loops
#print axioms signed_thresholds
#print axioms sham
#print axioms ambiguity
#print axioms predicted
#print axioms reset_needed
end Valence
