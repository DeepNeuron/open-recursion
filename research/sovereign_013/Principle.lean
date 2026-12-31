import Std
namespace Principle

abbrev State := Int × Int
def turn (s : State) : State := (s.2,-s.1)
def kick (a : Int) (s : State) : State := (s.1,s.2+a)
def mirror (s : State) : State := (-s.1,-s.2)
def meter (s : State) := s.1 * s.1

inductive Passive where
  | done (b : Bool)
  | rotate (q : Passive)
  | read (next : Int → Passive)

def see : Passive → State → Bool
  | .done b, _ => b
  | .rotate q, s => see q (turn s)
  | .read f, s => see (f (meter s)) s

theorem blind (p : Passive) (s : State) : see p (mirror s) = see p s := by
  induction p generalizing s with
  | done => rfl
  | rotate q ih => exact ih (turn s)
  | read next ih =>
    have h : meter (mirror s) = meter s := by simp [meter, mirror, Int.neg_mul_neg]
    rw [see, see, h, ih]

def half (a : Int) (s : State) := turn (kick a (turn s))
def shot (a : Int) (s : State) := (meter (half a s), half a (half a s))

theorem restored (a : Int) (s : State) : (shot a s).2 = s := by
  apply Prod.ext
  all_goals simp [shot, half, turn, kick]
  <;> omega

theorem contrast (s : State) :
    (shot (-1) s).1 - (shot 1 s).1 = 4*s.1 := by
  simp [shot, meter, half, turn, kick, Int.add_mul, Int.mul_add]
  <;> omega

theorem gain (s : State) (g : Int) :
    g * (shot (-1) s).1 - g * (shot 1 s).1 = 4*(g*s.1) := by
  rw [← Int.mul_sub, contrast, ← Int.mul_assoc, Int.mul_comm g 4, Int.mul_assoc]

-- A pair of noiseless gain-scaled readings a,b with additive polynomial drift.
def drift (c m q k t : Int) := c + m*t + q*(t*t) + k*(t*t*t)

theorem order0 (a b c : Int) :
    (a + drift c 0 0 0 0)
    - (b + drift c 0 0 0 1)
    = 1*(a-b) := by
  unfold drift
  omega

theorem order1 (a b c m : Int) :
    (a + drift c m 0 0 0)
    - (b + drift c m 0 0 1)
    - (b + drift c m 0 0 2)
    + (a + drift c m 0 0 3)
    = 2*(a-b) := by
  unfold drift
  omega

theorem order2 (a b c m q : Int) :
    (a + drift c m q 0 0)
    - (b + drift c m q 0 1)
    - (b + drift c m q 0 2)
    + (a + drift c m q 0 3)
    - (b + drift c m q 0 4)
    + (a + drift c m q 0 5)
    + (a + drift c m q 0 6)
    - (b + drift c m q 0 7)
    = 4*(a-b) := by
  unfold drift
  omega

theorem order3 (a b c m q k : Int) :
    (a + drift c m q k 0)
    - (b + drift c m q k 1)
    - (b + drift c m q k 2)
    + (a + drift c m q k 3)
    - (b + drift c m q k 4)
    + (a + drift c m q k 5)
    + (a + drift c m q k 6)
    - (b + drift c m q k 7)
    - (b + drift c m q k 8)
    + (a + drift c m q k 9)
    + (a + drift c m q k 10)
    - (b + drift c m q k 11)
    + (a + drift c m q k 12)
    - (b + drift c m q k 13)
    - (b + drift c m q k 14)
    + (a + drift c m q k 15)
    = 8*(a-b) := by
  unfold drift
  omega

theorem signSound (g x : Int) (hg : 0 < g) : 0 < g*x ↔ 0 < x := by
  constructor
  · intro h
    by_cases good : 0 < x
    · exact good
    have z : x ≤ 0 := by omega
    have h0 := Int.mul_le_mul_of_nonneg_left z (Int.le_of_lt hg)
    rw [Int.mul_zero] at h0
    omega
  · exact Int.mul_pos hg

theorem margin (trueScore report bound : Int)
    (lower : report-bound ≤ trueScore) (upper : trueScore ≤ report+bound)
    (away : bound < report ∨ report < -bound) :
    (0 < report ↔ 0 < trueScore) ∧ (report < 0 ↔ trueScore < 0) := by omega

theorem factPreserved {A : Type} (old new : A) (h : new = old) (adverse : A → Prop)
    (prior : adverse old) : adverse new := h.symm ▸ prior
#print axioms blind
#print axioms restored
#print axioms contrast
#print axioms order3
#print axioms signSound
end Principle
