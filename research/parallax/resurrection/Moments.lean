import Std

namespace Resurrection

/-- Common row and column terms vanish from the alternating square. -/
theorem background (r s c d x y : Int) :
    (r+c+x)+(s+d)-(r+d+y)-(s+c) = x-y := by omega

/-- Signed amplitudes. The second one will be negative in the application. -/
def signal (a b u v : Int) (n : Nat) : Int := u * a^n + v * b^n

def Agree (k : Nat) (s t : Nat → Int) := ∀ n, n < k → s n = t n

private theorem shift (a b u v q : Int) (n : Nat) :
    signal a b u v (n+1) - signal a b u v n * q =
      signal a b (u*(a-q)) (v*(b-q)) n := by
  have move (i w : Int) : w * i^(n+1) - w * i^n * q = w*(i-q)*i^n := by
    rw [Int.pow_succ,← Int.mul_assoc,Int.mul_sub,Int.sub_mul,
        Int.mul_right_comm w i,Int.mul_right_comm w q]
  unfold signal
  rw [Int.add_mul,← move,← move]
  omega

private theorem eliminate {a b c d u v w z : Int} {k : Nat}
    (h : Agree (k+1) (signal a b u v) (signal c d w z)) (q : Int) :
    Agree k (signal a b (u*(a-q)) (v*(b-q))) (signal c d (w*(c-q)) (z*(d-q))) := by
  intro n hn
  rw [← shift,← shift,h n (by omega),h (n+1) (by omega)]

/-- Apply three differences. The first rate must occur on the right. -/
private theorem root {a b c d u v w z : Int} (ab : a ≠ b) (hu : u ≠ 0)
    (h : Agree 4 (signal a b u v) (signal c d w z)) : a = c ∨ a = d := by
  have e := eliminate (eliminate (eliminate h b) c) d 0 (by decide)
  simp [signal, Int.mul_eq_zero, Int.sub_eq_zero, hu, ab] at e
  exact e

private theorem flip {a b c d u v w z : Int}
    (h : Agree 4 (signal a b u v) (signal c d w z)) :
    Agree 4 (signal b a v u) (signal c d w z) := by
  intro n hn
  rw [← h n hn]
  exact Int.add_comm _ _

private theorem weight {a b u v w z : Int} (ab : a ≠ b)
    (h : Agree 4 (signal a b u v) (signal a b w z)) : u = w ∧ v = z := by
  have e := eliminate h b 0 (by decide)
  simp [signal] at e
  have f := h 0 (by decide)
  simp [signal] at f
  have ne : a-b ≠ 0 := fun eq => ab (Int.sub_eq_zero.mp eq)
  have eq := Int.eq_of_mul_eq_mul_right ne e
  omega

/-- Uniform in the rate and amplitude bounds. Signs orient the two poles. -/
theorem four {a b c d u v w z : Int} (ab : a ≠ b) (cd : c ≠ d)
    (hu : 0 < u) (hv : 0 < v) (hw : 0 < w)
    (h : Agree 4 (signal a b u (-v)) (signal c d w (-z))) :
    a = c ∧ b = d ∧ u = w ∧ v = z := by
  have left := root ab (by omega) h
  have right := root ab.symm (by omega) (flip h)
  rcases left with rfl|rfl <;> rcases right with e|e
  · omega
  · subst d
    have := weight ab h
    omega
  · subst c
    have := weight ab.symm (flip h)
    omega
  · omega

theorem three :
    Agree 3 (signal 1 2 1 (-3)) (signal 4 3 1 (-3)) ∧
    (1 : Int) < 2 ∧ (4 : Int) > 3 ∧
    signal 1 2 1 (-3) 3 = -23 ∧ signal 4 3 1 (-3) 3 = -17 := by
  refine ⟨?_, by decide, by decide, by decide, by decide⟩
  intro n hn
  have : n = 0 ∨ n = 1 ∨ n = 2 := by omega
  rcases this with rfl | rfl | rfl <;> decide

/-- A previously unmodeled delayed pole evades any fixed prefix. -/
def extra (s : Nat → Int) (k : Nat) (rate : Int) (n : Nat) :=
  s n + if n < k then 0 else rate^(n-k)

theorem delayed (s : Nat → Int) (k : Nat) (rate : Int) :
    Agree k s (extra s k rate) ∧ s k ≠ extra s k rate k := by
  constructor
  · intro n hn; simp [extra,hn]
  · simp [extra]; omega

end Resurrection
