import Init

/- Unnormalized nonnegative integer laws in the order 00,01,10,11.
   Divide a row by its (positive) sum to read it as probabilities. -/
namespace Unknown

def Mixture (a b c d : Nat) :=
  ∃ x y z : Nat, x+y+z = a+b+c+d ∧
    16*a = 9*x+4*y+z ∧ 16*b = 3*x+4*y+3*z ∧
    16*c = 3*x+4*y+3*z ∧ 16*d = x+4*y+9*z

/-- Five nonnegative bets scaled by 8. Each costs 8 per unit mass. -/
def NoGain (a b c d : Nat) :=
  let cost := 8*(a+b+c+d)
  8*a+12*b+4*c+8*d ≤ cost ∧ 8*a+4*b+12*c+8*d ≤ cost ∧
  2*a+12*b+12*c+6*d ≤ cost ∧ 11*a+3*b+3*c+11*d ≤ cost ∧
  6*a+12*b+12*c+2*d ≤ cost

theorem old_valid : NoGain 9 3 3 1 ∧ NoGain 4 4 4 4 ∧ NoGain 1 3 3 9 := by
  unfold NoGain
  decide

theorem complete (a b c d : Nat) : Mixture a b c d ↔ NoGain a b c d := by
  constructor
  · rintro ⟨x,y,z,h⟩
    unfold NoGain
    omega
  · intro h
    unfold NoGain at h
    refine ⟨3*a+d-2*(b+c), 5*(b+c)-3*(a+d), a+3*d-2*(b+c), ?_⟩
    omega

theorem invisible : Mixture 5 3 3 5 := by
  exact ⟨8,0,8, by decide⟩

/-- For any continuation values, an extreme setting does at least as
    well as the new law. This includes future adaptive experiments. -/
def low (a b c d : Nat) := 9*a+3*b+3*c+d
def mid (a b c d : Nat) := 4*(a+b+c+d)
def high (a b c d : Nat) := a+3*b+3*c+9*d
def target (a b c d : Nat) := 5*a+3*b+3*c+5*d

inductive Audit where
  | leaf (payout : Nat)
  | read (a b c d : Audit)

/-- For depth n, use a full tree with 0/1 leaves to obtain probability
    numerators with denominator 16^n. Pad early stops by repeating leaves. -/
def Audit.newLaw : Audit → Nat
  | .leaf p => p
  | .read a b c d => target a.newLaw b.newLaw c.newLaw d.newLaw

def Audit.oldBest : Audit → Nat
  | .leaf p => p
  | .read a b c d =>
    max (low a.oldBest b.oldBest c.oldBest d.oldBest)
      (max (mid a.oldBest b.oldBest c.oldBest d.oldBest)
        (high a.oldBest b.oldBest c.oldBest d.oldBest))

theorem no_power (t : Audit) : t.newLaw ≤ t.oldBest := by
  induction t with
  | leaf => exact Nat.le_refl _
  | read a b c d ha hb hc hd =>
    rw [Audit.newLaw, Audit.oldBest]
    unfold low mid high target
    omega

theorem full_support (t : Audit) : t.newLaw = 0 ↔ t.oldBest = 0 := by
  induction t with
  | leaf => exact Iff.rfl
  | read a b c d ha hb hc hd =>
    rw [Audit.newLaw, Audit.oldBest]
    unfold low mid high target
    omega

private theorem cross (a b x y : Nat) : a*x*(b*y) = a*b*(x*y) := by ac_rfl
private theorem crossL (a x y : Nat) : a*x*y = a*(x*y) := Nat.mul_assoc _ _ _
private theorem crossR (b x y : Nat) : x*(b*y) = b*(x*y) := by ac_rfl

/-- Strict separation at block length two for nontrivial mixtures.
    The products here use the unnormalized 16-fold row. -/
theorem determinant (x y z : Nat) :
    (9*x+4*y+z)*(x+4*y+9*z) =
    (3*x+4*y+3*z)*(3*x+4*y+3*z) + 16*(x*y) + 64*(x*z) + 16*(y*z) := by
  simp only [Nat.add_mul, Nat.mul_add]
  simp only [cross 9 4 x y, cross 9 9 x z, cross 4 4 y y, cross 4 9 y z,
    crossL 9 x x, crossL 4 y x, crossR 4 z y, crossR 9 z z,
    cross 3 3 x x, cross 3 4 x y, cross 3 3 x z, cross 4 3 y x,
    cross 4 3 y z, cross 3 3 z x, cross 3 4 z y, cross 3 3 z z]
  rw [Nat.mul_comm y x, Nat.mul_comm z x, Nat.mul_comm z y]
  omega

theorem positive_contrast (a b d x y z : Nat)
    (ha : 16*a = 9*x+4*y+z) (hb : 16*b = 3*x+4*y+3*z)
    (hd : 16*d = x+4*y+9*z) (mix : 0 < x*y+x*z+y*z) : b*b < a*d := by
  have eq := determinant x y z
  rw [← ha, ← hb, ← hd, cross 16 16 a d, cross 16 16 b b] at eq
  omega

/-- A sufficiently small stake gives strict expected contraction of
    inverse wealth. Win factor (m+1)/m, loss factor (2m-1)/(2m). -/
theorem tune (win loss : Nat) (edge : loss < 2*win) :
    ∃ m : Nat, 0 < m ∧ loss*(m+1) < win*(2*m-1) := by
  let m := win+loss+1
  refine ⟨m, by omega, ?_⟩
  have scaled := Nat.mul_le_mul_right m edge
  rw [Nat.succ_mul, Nat.mul_assoc] at scaled
  rw [Nat.mul_add, Nat.mul_one, Nat.mul_sub, Nat.mul_one, Nat.mul_left_comm win 2 m]
  omega

#print axioms old_valid
#print axioms complete
#print axioms invisible
#print axioms no_power
#print axioms full_support
#print axioms determinant
#print axioms positive_contrast
#print axioms tune
end Unknown
