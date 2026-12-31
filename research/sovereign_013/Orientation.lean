import Std
namespace Orientation

-- No internal calibration identifies the direction if the drive can also be mirrored.
inductive Experiment where
  | stop (b : Bool)
  | rotate (p : Experiment)
  | drive (amount : Int) (p : Experiment)
  | read (k : Int → Experiment)

def play (polarity : Int) : Experiment → Int → Int → Bool
  | .stop b, _, _ => b
  | .rotate p, x, v => play polarity p v (-x)
  | .drive a p, x, v => play polarity p x (v+polarity*a)
  | .read k, x, v => play polarity (k (x*x)) x v

theorem mirror (p : Experiment) (x v s : Int) :
    play (-s) p (-x) (-v) = play s p x v := by
  induction p generalizing x v with
  | stop => rfl
  | rotate p ih => exact ih v (-x)
  | drive a p ih =>
    have e : -v + -s*a = -(v+s*a) := by rw [Int.neg_mul]; omega
    rw [play, play, e, ih]
  | read k ih =>
    rw [play, play, Int.neg_mul_neg, ih]

theorem noUniversal (p : Experiment) :
    ¬ (play 1 p 1 2 = true ∧ play (-1) p (-1) (-2) = false) := by
  rw [mirror p 1 2 1]
  simp
  <;> grind

-- A general reversible reindexing may preserve an answer but cannot break a tie.
theorem cannotSplit {A B : Type} (f : A → B) (u v : A) (same : u = v) : f u = f v :=
  congrArg f same
theorem noDeletion {A B : Type} (f : A → B) (back : B → A)
    (undo : ∀ x, back (f x) = x) (u v : A) (diff : u ≠ v) : f u ≠ f v := by
  intro h
  exact diff (by rw [← undo u, ← undo v, h])

-- Local chart agreement along two edges cannot explain an odd sign flip on the third.
theorem nonGluing (a b c : Int) (nz : a ≠ 0)
    (ab : a = b) (bc : b = c) (ca : c = -a) : False := by omega

-- Exploratory relaxation. Any nonzero linear contrast immune to cubic
-- drift on distinct consecutive reads needs at least five samples.
theorem fourImpossible (a b c d : Int)
    (m0 : a+b+c+d=0) (m1 : b+2*c+3*d=0)
    (m2 : b+4*c+9*d=0) (m3 : b+8*c+27*d=0) :
    a=0 ∧ b=0 ∧ c=0 ∧ d=0 := by omega

def offset (c m q k t : Int) := c + m*t + q*(t*t) + k*(t*t*t)

theorem fiveWork (a b c m q k : Int) :
    (a + offset c m q k 0) - 4*(b + offset c m q k 1) +
    6*(a + offset c m q k 2) - 4*(b + offset c m q k 3) +
    (a + offset c m q k 4) = 8*(a-b) := by
  unfold offset
  omega

#print axioms mirror
#print axioms noUniversal
#print axioms fourImpossible
#print axioms fiveWork
end Orientation
