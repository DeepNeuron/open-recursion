import Std

/-!
One raw bit splits the four equally weighted worlds into two cells.
Each cell contains one low and one high world. The cost of a raw read
is c per world. A composite costs 2c. All rewards below are sums.
-/
namespace Threshold

def base (l h : Int) := max 0 (l+h)
def oracle (l h : Int) := max 0 l + max 0 h
def act (b : Bool) (x : Int) := if b then x else 0

inductive Branch
  | stop (keep : Bool)
  | read (keepLow keepHigh : Bool)

def payoff (l h c : Int) : Branch → Int
  | .stop k => act k (l+h) - 2*c
  | .read x y => act x l + act y h - 4*c

def best (l h c : Int) := max (base l h - 2*c) (oracle l h - 4*c)

theorem branch_bound (l h c : Int) (b : Branch) : payoff l h c b ≤ best l h c := by
  cases b with
  | stop k => cases k <;> simp [payoff, act, best, base, oracle] <;> omega
  | read x y => cases x <;> cases y <;> simp [payoff, act, best, base, oracle] <;> omega

theorem attainable (l h c : Int) : ∃ b, payoff l h c b = best l h c := by
  by_cases e : oracle l h - 4*c ≤ base l h - 2*c
  · refine ⟨.stop (decide (0 ≤ l+h)), ?_⟩
    unfold best
    unfold base at e
    simp only [payoff, base, act, decide_eq_true_eq]
    split <;> omega
  · refine ⟨.read (decide (0 ≤ l)) (decide (0 ≤ h)), ?_⟩
    unfold best
    unfold oracle at e
    simp only [payoff, oracle, act, decide_eq_true_eq]
    split <;> split <;> omega

-- Each paid policy is either two branches after a raw read or a
-- composite with one action in each of the four worlds.
inductive Experiment
  | raw (zero one : Branch)
  | composite (lowA highA lowB highB : Bool)

def score (l h c : Int) : Experiment → Int
  | .raw a b => payoff l h c a + payoff l h c b
  | .composite a b d e => payoff l h c (.read a b) + payoff l h c (.read d e)

theorem optimum (l h c : Int) :
    (∀ q, score l h c q ≤ 2*best l h c) ∧
    (∃ q, score l h c q = 2*best l h c) := by
  constructor
  · intro q
    cases q with
    | raw a b =>
      have ha := branch_bound l h c a
      have hb := branch_bound l h c b
      rw [score]
      omega
    | composite a b d e =>
      have ha := branch_bound l h c (.read a b)
      have hb := branch_bound l h c (.read d e)
      rw [score]
      omega
  · obtain ⟨b, hb⟩ := attainable l h c
    exact ⟨.raw b b, by rw [score, hb]; omega⟩

theorem worth (l h c : Int) (order : l ≤ h) (fee : c > 0) :
    (∃ q, score l h c q > 2*base l h) ↔ l < -4*c ∧ 4*c < h := by
  obtain ⟨upper, q, hit⟩ := optimum l h c
  constructor
  · rintro ⟨r, hr⟩
    have u := upper r
    unfold best base oracle at *
    omega
  · intro e
    refine ⟨q, ?_⟩
    unfold best base oracle at *
    omega

-- One tick = 1/8 payoff unit. A strict comparison at 2 followed
-- by the opposite strict comparison at 6. No known theta prior.
def fits (v : Int) := 0 ≤ v ∧ v ≤ 12 ∧ 2 < v ∧ v < 6
def low (v d : Int) := 8*v - 16 - d
def high (v d : Int) := 8*v + 16 - d

theorem compatible (v : Int) : fits v ↔ v = 3 ∨ v = 4 ∨ v = 5 := by
  unfold fits
  omega

-- Switch scores zero. Include every competitor, even keeping without reading.
def switchOptimal (d : Int) := ∀ v, fits v →
  low v d + high v d ≤ 0 ∧ best (low v d) (high v d) 1 ≤ 0

def switchEverywhere (d : Int) := ∀ v, fits v → low v d ≤ 0 ∧ high v d ≤ 0

theorem paid_boundary (d : Int) : switchOptimal d ↔ 52 ≤ d := by
  constructor
  · intro h
    have e := h 5 (by unfold fits; decide)
    unfold best base oracle low high at e
    omega
  · intro h v hv
    unfold fits at hv
    unfold best base oracle low high
    omega

theorem free_boundary (d : Int) : switchEverywhere d ↔ 56 ≤ d := by
  constructor
  · intro h
    have e := h 5 (by unfold fits; decide)
    unfold low high at e
    omega
  · intro h v hv
    unfold fits at hv
    unfold low high
    omega

theorem strict_price (v d : Int) (hv : fits v) (hd : 52 < d) :
    best (low v d) (high v d) 1 < 0 := by
  unfold fits at hv
  unfold best base oracle low high
  omega

theorem strict_state (v d : Int) (hv : fits v) (hd : 56 < d) :
    low v d < 0 ∧ high v d < 0 := by
  unfold fits at hv
  unfold low high
  omega

-- Single raw observation alone cannot help. At d=4 a parity read
-- beats both immediate actions under each surviving valuation.
theorem complementarity (v : Int) (hv : fits v) (a b : Bool) :
    score (low v 32) (high v 32) 1 (.raw (.stop a) (.stop b)) <
      2*base (low v 32) (high v 32) ∧
    2*base (low v 32) (high v 32) <
      score (low v 32) (high v 32) 1 (.composite false true false true) := by
  unfold fits at hv
  cases a <;> cases b <;> simp [score, payoff, act, low, high, base] <;> omega

theorem ambiguity :
    best (low 3 44) (high 3 44) 1 < 0 ∧
    best (low 4 44) (high 4 44) 1 = 0 ∧
    best (low 5 44) (high 5 44) 1 > 0 ∧
    best (low 5 52) (high 5 52) 1 = 0 ∧ high 5 56 = 0 := by decide

-- At price 8, either fixed route earns -16 ticks per low/high pair.
-- The parity policy always takes the matched route and pays 4 ticks
-- per pair. It improves by 12/16 = 3/4 unit per world.
theorem return_value (v : Int) (hv : fits v) :
    low v 64 + high v 64 < -16 ∧
    (-4 : Int) - max (-16) (low v 64 + high v 64) = 12 := by
  unfold fits at hv
  unfold low high
  omega

end Threshold

#print axioms Threshold.optimum
#print axioms Threshold.worth
#print axioms Threshold.compatible
#print axioms Threshold.paid_boundary
#print axioms Threshold.free_boundary
#print axioms Threshold.strict_price
#print axioms Threshold.strict_state
#print axioms Threshold.complementarity
#print axioms Threshold.ambiguity
#print axioms Threshold.return_value
