import Std

namespace Race

/-- Use true for route A. A rule is an arbitrary delay update on A.
B acts by exchanging the two loads, applying the same rule and exchanging back. -/
abbrev Rule := Nat → Nat
def Valid (f : Rule) := ∀ q, q ≤ 6 → f q ≤ 6

def visit (f : Rule) (q : Nat) (a : Bool) :=
  if a then f q else 6 - f (6-q)

def walk (f : Rule) (q : Nat) (w : List Bool) := w.foldl (visit f) q

theorem closed {f : Rule} (hf : Valid f) (q : Nat) (hq : q ≤ 6) (a : Bool) :
    visit f q a ≤ 6 := by
  cases a
  · simp [visit]
  · exact hf q hq

theorem exchange {f : Rule} (hf : Valid f) (q : Nat) (hq : q ≤ 6) (a : Bool) :
    visit f (6-q) (!a) = 6 - visit f q a := by
  have hb := hf (6-q) (by omega)
  cases a <;> simp [visit, show 6-(6-q) = q by omega] <;> omega

theorem mirror {f : Rule} (hf : Valid f) (w : List Bool)
    (q : Nat) (hq : q ≤ 6) :
    walk f (6-q) (w.map Bool.not) = 6 - walk f q w := by
  induction w generalizing q with
  | nil => rfl
  | cons a w ih =>
    simp only [List.map_cons, walk, List.foldl_cons, exchange hf q hq a]
    exact ih _ (closed hf q hq a)

/-- A mirrored path has the same number of free digit streams. -/
def weight (q : Nat) (a : Bool) :=
  if q = 3 then 2 else if decide (q < 3) = a then 3 else 1

def mass (f : Rule) (q : Nat) : List Bool → Nat
  | [] => 1
  | a :: w => weight q a * mass f (visit f q a) w

theorem equal_mass {f : Rule} (hf : Valid f) (w : List Bool)
    (q : Nat) (hq : q ≤ 6) :
    mass f (6-q) (w.map Bool.not) = mass f q w := by
  induction w generalizing q with
  | nil => rfl
  | cons a w ih =>
    have ew : weight (6-q) (!a) = weight q a := by
      cases a <;> simp [weight] <;> (repeat' split) <;> omega
    simp only [List.map_cons, mass, exchange hf q hq a, ew, ih _ (closed hf q hq a)]

def delay (q : Nat) (a : Bool) := if a then 1+q else 7-q

/-- Strict paid preference for A or B when the other route is free. -/
def buys (q c : Nat) (a : Bool) := delay q a + c < delay q (!a)

theorem opposite (q c : Nat) (hq : q ≤ 6) (a : Bool) :
    buys (6-q) c (!a) ↔ buys q c a := by
  cases a <;> simp [buys, delay] <;> omega

theorem neither_at_origin (a : Bool) (c : Nat) : ¬ buys 3 c a := by
  cases a <;> simp [buys, delay]

theorem no_double_buy (q c : Nat) (a : Bool) :
    ¬ (buys q c a ∧ buys q c (!a)) := by
  simp [buys]
  omega

/-- An equivariant deterministic transition cannot leave the fixed set
from a fixed state without an asymmetric input. -/
theorem symmetric_step {S : Type} (flip update : S → S)
    (equivariant : ∀ s, update (flip s) = flip (update s))
    (s : S) (fixed : flip s = s) : flip (update s) = update s := by
  rw [← equivariant, fixed]

/-- Winning a pulse race has the same strict choice rule as maximizing
negative time. No reward accumulator need exist. -/
theorem implicit_objective (free paid toll : Nat) :
    paid + toll < free ↔ -(free : Int) < -(paid : Int) - toll := by omega

/-- Any strictly equalized pair suppresses payment under the tie rule. -/
theorem equalized (t c : Nat) : ¬ t + c < t := by omega

/-- An unrestricted residual can cancel any proposed label bonus. -/
theorem decomposition (bonus residual : Bool → Int) (a : Bool) :
    bonus a + (residual a - bonus a) = residual a := by omega

/-- An adjacent transposition cannot change a readout when visits commute. -/
theorem commute_swap (f : Rule) (u v : List Bool) (q : Nat)
    (comm : ∀ i, visit f (visit f i true) false = visit f (visit f i false) true) :
    walk f q (u ++ true :: false :: v) = walk f q (u ++ false :: true :: v) := by
  simp only [walk, List.foldl_append, List.foldl_cons, comm]

-- A stricter post-census witness. Only visits four and five change order.
def exampleRule (q : Nat) := [0,0,2,4,3,4,5].getD q q
def left : List Bool := [true,true,false,true,false,false]
def right : List Bool := [true,true,false,false,true,false]

def elapsed (f : Rule) (q : Nat) : List Bool → Nat
  | [] => 0
  | a :: w => delay q a + elapsed f (visit f q a) w

theorem matched :
    left.count true = 3 ∧ right.count true = 3 ∧
    left.count false = 3 ∧ right.count false = 3 ∧
    left.head? = right.head? ∧ left.getLast? = right.getLast? ∧
    elapsed exampleRule 3 left = 25 ∧ elapsed exampleRule 3 right = 25 ∧
    mass exampleRule 3 left = 24 ∧ mass exampleRule 3 right = 24 ∧
    walk exampleRule 3 left = 2 ∧ walk exampleRule 3 right = 4 := by decide

theorem paid_reversal :
    delay (walk exampleRule 3 left) true + 1 < delay (walk exampleRule 3 left) false ∧
    delay (walk exampleRule 3 right) false + 1 < delay (walk exampleRule 3 right) true
    := by decide

/-- A history-independent value of A and B alone cannot explain both
purchases with the same positive price. -/
theorem no_static_sign (a b price : Int) (h : price > 0) :
    ¬ (a - price > b ∧ b - price > a) := by omega

/-- The registered three-credit example, distinct from the stricter pair. -/
def firstRule (q : Nat) := [0,0,1,2,3,5,5].getD q q
theorem high_price :
    let u := walk firstRule 3 [true,true,true,false,false,false]
    let v := walk firstRule 3 [false,false,true,true,true,false]
    delay u true + 3 < delay u false ∧ delay v false + 3 < delay v true := by
  decide

#print axioms commute_swap
#print axioms matched
#print axioms paid_reversal
#print axioms no_static_sign
#print axioms high_price
#print axioms mirror
#print axioms equal_mass
#print axioms opposite
#print axioms neither_at_origin
#print axioms no_double_buy
#print axioms symmetric_step
#print axioms implicit_objective
#print axioms equalized
#print axioms decomposition
end Race
