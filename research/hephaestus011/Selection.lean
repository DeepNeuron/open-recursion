import Std

/-!
The answer is a new fair bit each generation. Location stays with
weight a, switches with weight b. The two weights can be any natural
numbers with a ≥ b and positive sum for the probabilistic interpretation.
The cost c is in units of an eight-unit correct-answer bonus.

An oracle observer remembers the entire sequence of feedback events.
On every true answer it sees the location, even when it did not probe.
On false answers the probe would always have read zero. Actual query
histories are reconstructible from these events and the policy.
-/
namespace Selection

inductive Act where
  | guess (prediction : Bool)
  | probe (port onZero onOne : Bool)
  deriving Repr

-- Arg order: charge, action, location, truth.
def reward (c : Nat) (act : Act) (j answer : Bool) : Nat :=
  match act with
  | .guess pred => if pred == answer then 16 else 8
  | .probe port lo hi =>
    let reading := port == j && answer
    let pred := if reading then hi else lo
    (if pred == answer then 16 else 8) - c

-- Unnormalized reward for location masses x,y and both equally likely answers.
def stage (c x y : Nat) (u : Act) :=
  x * (reward c u false false + reward c u false true) +
  y * (reward c u true false + reward c u true true)

def ask (port : Bool) := Act.probe port false true

-- A query aimed at a most likely location is stage-optimal at costs 0,1,2.
theorem stage_best (x y c : Nat) (hc : c ≤ 2) (port : Bool)
    (h : if port then x ≤ y else y ≤ x) (u : Act) :
    stage c x y u ≤ stage c x y (ask port) := by
  have casesC : c = 0 ∨ c = 1 ∨ c = 2 := by omega
  rcases casesC with e | e | e <;> subst c <;> cases port <;> cases u with
  | guess pred =>
    cases pred <;> simp [stage, reward, ask] at * <;> omega
  | probe i lo hi =>
    cases i <;> cases lo <;> cases hi <;> simp [stage, reward, ask] at * <;> omega

-- none means false truth. some j means true truth at location j.
abbrev Event := Option Bool
abbrev Observer := List Event → Act
def after (s : Observer) (e : Event) : Observer := fun es => s (e :: es)
def refresh (port : Bool) (e : Event) := e.getD port

-- This strategy can be run with only one inherited bit.
def tracker (port : Bool) : Observer
  | [] => ask port
  | e :: es => tracker (refresh port e) es

-- Its update really is computable from the old bit, reading and truth.
def transmit (port reading truth : Bool) : Bool :=
  if truth && !reading then !port else port

theorem implementable (port j truth : Bool) :
    transmit port (port == j && truth) truth =
      refresh port (if truth then some j else none) := by
  cases port <;> cases j <;> cases truth <;> rfl

-- The receiver needs to observe something. Holding the inherited
-- bit fixed, the same location still permits either answer.
theorem fresh_needed (port : Bool) (predict : Bool → Bool) :
    ∃ answer, predict port ≠ answer := by
  exact ⟨!(predict port), by cases predict port <;> decide⟩

-- Divide by (x+y)*(2*(a+b))^n to obtain expected total payoff.
-- On zero, neither location is excluded. On one the location is known.
def value (a b c : Nat) : Nat → Nat → Nat → Observer → Nat
  | 0, _, _, _ => 0
  | n+1, x, y, s =>
      stage c x y (s []) * (a+b) * (2*(a+b))^n +
      value a b c n (a*x+b*y) (b*x+a*y) (after s none) +
      value a b c n (a*x) (b*x) (after s (some false)) +
      value a b c n (b*y) (a*y) (after s (some true))

theorem keep (a b x y : Nat) (hab : b ≤ a) (hy : y ≤ x) :
    b*x + a*y ≤ a*x + b*y := by
  have e := Nat.mul_le_mul_left (a-b) hy
  rw [Nat.sub_mul, Nat.sub_mul] at e
  have ey := Nat.mul_le_mul_right y hab
  have ex := Nat.mul_le_mul_right x hab
  omega

-- All finite horizons. The relaxed full-history observer cannot beat
-- asking the indicated question and updating that single bit.
theorem optimal (a b c : Nat) (hab : b ≤ a) (hc : c ≤ 2)
    (n x y : Nat) (port : Bool) (h : if port then x ≤ y else y ≤ x)
    (s : Observer) :
    value a b c n x y s ≤ value a b c n x y (tracker port) := by
  induction n generalizing x y port s with
  | zero => exact Nat.le_refl _
  | succ n ih =>
    have z : if port then a*x+b*y ≤ b*x+a*y else b*x+a*y ≤ a*x+b*y := by
      cases port
      · exact keep a b x y hab h
      · have e := keep a b y x hab h
        simp only [if_true]
        omega
    simp only [value]
    refine Nat.add_le_add (Nat.add_le_add (Nat.add_le_add ?_ ?_) ?_) ?_
    · exact Nat.mul_le_mul_right _ (Nat.mul_le_mul_right _ (stage_best x y c hc port h (s [])))
    · exact ih _ _ port z (after s none)
    · exact ih _ _ false (Nat.mul_le_mul_right x hab) (after s (some false))
    · exact ih _ _ true (Nat.mul_le_mul_right y hab) (after s (some true))

end Selection

#print axioms Selection.stage_best
#print axioms Selection.implementable
#print axioms Selection.fresh_needed
#print axioms Selection.optimal

set_option maxHeartbeats 2000000 in
theorem Selection.primary :
    Selection.value 9 1 1 8 1 1 (Selection.tracker false) * 78125 =
    8784836 * (2 * 20^8) := by decide +kernel
#print axioms Selection.primary

-- Positive masses of two competing inherited rules. Normalization
-- cancels in their odds. A fitter rule multiplies its relative mass
-- by a strictly larger factor, even in a mixed population.
theorem Selection.odds (x y high low : Nat) (hx : 0 < x) (hy : 0 < y)
    (better : low < high) :
    (x * high) * y > x * (y * low) := by
  rw [Nat.mul_assoc, Nat.mul_comm high y]
  exact Nat.mul_lt_mul_of_pos_left (Nat.mul_lt_mul_of_pos_left better hy) hx

#print axioms Selection.odds
