import Init

namespace Endogenous

variable {E : Type}

/-- The coordinate labels are arbitrary. Only their differences are scored. -/
def gap (a b : Nat) := (a - b) + (b - a)

def SameGeometry (p q : E → Nat) : Prop :=
  ∀ x y, gap (p x) (p y) = gap (q x) (q y)

/-- Rank zero and rank n are attained by p, but the reader need not know
    which events they are. Any equally bounded realization is p or its mirror. -/
theorem rigid (p q : E → Nat) (n : Nat)
    (hp : ∀ x, p x ≤ n) (hq : ∀ x, q x ≤ n)
    (lo hi : E) (a : p lo = 0) (b : p hi = n) :
    SameGeometry p q ↔ q = p ∨ q = fun x => n - p x := by
  constructor
  · intro same
    have span := same lo hi
    unfold gap at span
    have ends : q lo = 0 ∨ q lo = n := by
      have := hq lo
      have := hq hi
      omega
    rcases ends with h | h
    · left
      funext x
      have e := same lo x
      unfold gap at e
      omega
    · right
      funext x
      have e := same lo x
      have := hq x
      unfold gap at e
      omega
  · rintro (rfl|rfl) x y
    · rfl
    · have := hp x
      have := hp y
      simp only [gap]
      omega

/-- A temporal coordinate that takes values 0,...,n has an indistinguishable
    reversal whenever the evidence is insensitive to orientation. -/
theorem noArrow {R : Type} (evidence : (E → Nat) → R) (valid : (E → Nat) → Prop)
    (p : E → Nat) (n : Nat) (lo : E) (a : p lo = 0) (pos : 0 < n)
    (forward : valid p) (backward : valid (fun x => n - p x))
    (same : evidence p = evidence (fun x => n - p x)) :
    ¬∃ read : R → E → Nat, ∀ q, valid q → read (evidence q) = q := by
  rintro ⟨read, correct⟩
  have e := (correct p forward).symm.trans
    ((congrArg read same).trans (correct _ backward))
  have clash : p lo = n - p lo := congrFun e lo
  omega

/-- A chronology alone cannot calibrate a time unit. -/
theorem rescale (p : E → Nat) (factor : Nat) (pos : 0 < factor) (x y : E) :
    p x < p y ↔ factor * p x < factor * p y := by
  constructor
  · exact fun h => Nat.mul_lt_mul_of_pos_left h pos
  · intro h
    by_cases e : p x < p y
    · exact e
    · exact False.elim ((Nat.not_le_of_lt h) (Nat.mul_le_mul_left _ (Nat.le_of_not_gt e)))

end Endogenous

#print axioms Endogenous.rigid
#print axioms Endogenous.noArrow
#print axioms Endogenous.rescale

namespace Endogenous

variable {S : Type}

/-- Source already includes the candidate polarity. The first register
    value is free, since its predecessor is outside the archive. -/
def Lag (s r : Nat → S) (n : Nat) : Prop := ∀ i, i < n → r (i+1) = s i

def mirror (s : Nat → S) (n : Nat) : Nat → S := fun i => s (n-i)

/-- Reversing the same copy mechanism turns lag into anticipation. -/
theorem reversedLag (s r : Nat → S) (n : Nat) :
    Lag (mirror s n) (mirror r n) n ↔ ∀ i, i < n → r i = s (i+1) := by
  constructor
  · intro h i hi
    have e := h (n-(i+1)) (by omega)
    unfold mirror at e
    rwa [show n - (n-(i+1)+1) = i by omega, show n - (n-(i+1)) = i+1 by omega] at e
  · intro h i hi
    unfold mirror
    rw [h (n-(i+1)) (by omega), show n-(i+1)+1 = n-i by omega]

/-- For a fixed law, the reverse also fits precisely when the free
    endpoint matches and the source repeats every two steps in the window. -/
theorem twoStep (s r : Nat → S) (n : Nat) (pos : 0 < n) (h : Lag s r n) :
    Lag (mirror s n) (mirror r n) n ↔
      r 0 = s 1 ∧ ∀ i, i+2 ≤ n → s i = s (i+2) := by
  rw [reversedLag]
  constructor
  · intro lead
    refine ⟨lead 0 pos, ?_⟩
    intro i hi
    exact (h i (by omega)).symm.trans (lead (i+1) (by omega))
  · rintro ⟨first, repeatTwo⟩ i hi
    cases i with
    | zero => exact first
    | succ k => exact (h k (by omega)).trans (repeatTwo k (by omega))

/-- Adding the reverse of every candidate leaves the set of possible
    pairwise distances unchanged, even for ambiguous archives. -/
theorem closure {E : Type} (valid : (E → Nat) → Prop) (n : Nat)
    (bounded : ∀ p, valid p → ∀ x, p x ≤ n) (x y : E) (d : Nat) :
    (∃ p, valid p ∧ gap (p x) (p y) = d) ↔
    (∃ p, valid p ∧ (gap (p x) (p y) = d ∨ gap (n-p x) (n-p y) = d)) := by
  constructor
  · rintro ⟨p,h,g⟩
    exact ⟨p,h,.inl g⟩
  · rintro ⟨p,h,g⟩
    refine ⟨p,h,?_⟩
    have := bounded p h x
    have := bounded p h y
    unfold gap at *
    omega

end Endogenous

#print axioms Endogenous.reversedLag
#print axioms Endogenous.twoStep
#print axioms Endogenous.closure
