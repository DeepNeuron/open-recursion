import Std

/- PRE-8276. Codex GPT-6 at Deep Prasad's request, 2026-12-28.
   Limitation origin unknown. Ten equally weighted ranks, full cohorts. -/
namespace Fulfillment

def truth (k i : Nat) (a : Bool) : Bool :=
  decide (i < (if a then k else 2))

def report (k i : Nat) (a : Bool) : Bool :=
  truth k i a || (a && decide (i < 8))

theorem same_bit (k i : Nat) (a : Bool) (hk : k ≤ 8) :
    report k i a = truth 8 i a := by
  cases a
  · simp [report, truth]
  · by_cases h : i < 8
    · simp [report, truth, h]
    · have h' : ¬i < k := by omega
      simp [report, truth, h, h']

abbrev History := List (Bool × Bool)
abbrev Policy := History → Bool

-- History is newest-first. The same policy may condition on the full log.
def run (k : Nat) (policy : Policy) : History → List Nat → History
  | log, [] => log
  | log, i::is =>
    let a := policy log
    run k policy ((a, report k i a)::log) is

theorem indistinguishable (k j : Nat) (hk : k ≤ 8) (hj : j ≤ 8)
    (policy : Policy) (log : History) (is : List Nat) :
    run k policy log is = run j policy log is := by
  induction is generalizing log with
  | nil => rfl
  | cons i is ih =>
    simp only [run, same_bit k i _ hk, same_bit j i _ hj]
    exact ih _

theorem classifier_fails (p : Policy) (is : List Nat) (predict : History → Bool) :
    ¬ (predict (run 8 p [] is) = true ∧ predict (run 0 p [] is) = false) := by
  rw [indistinguishable 8 0 (by decide) (by decide) p [] is]
  simp

def total (f : Nat → Bool) := ((List.range 10).filter f).length
def rate (k : Nat) (a clean : Bool) :=
  total (fun i => if clean then truth k i a else report k i a)

theorem same_rate (k : Nat) (hk : k ≤ 8) (a : Bool) :
    rate k a false = if a then 8 else 2 := by
  simp only [rate, Bool.false_eq_true, if_false, same_bit k _ a hk]
  cases a <;> decide

def next (k f : Nat) (clean : Bool) :=
  10 * rate k (decide (50 ≤ f)) clean

theorem fixed_points (k f : Nat) (hk : k ≤ 8) :
    next k f false = f ↔ f = 20 ∨ f = 80 := by
  unfold next
  rw [same_rate k hk]
  by_cases h : 50 ≤ f <;> simp [h] <;> omega

def gain (k : Nat) : Int :=
  (rate k true true : Int) - rate k false true

theorem effects :
    [8,5,2,0].map gain = [6,3,0,-2] ∧
    [8,5,2,0].map (fun k => gain k - 2) = [4,1,-2,-4] ∧
    [8,5,2,0].map (fun k => next k 80 true) = [80,50,20,0] := by
  decide

-- In the sensitivity analysis neither arm has a known truth count.
def fits (n r e y : Int) : Prop :=
  0 ≤ y ∧ y ≤ n ∧ r-e ≤ y ∧ y ≤ r+e

def low (n r0 r1 e0 e1 : Int) := max 0 (r1-e1) - min n (r0+e0)
def high (n r0 r1 e0 e1 : Int) := min n (r1+e1) - max 0 (r0-e0)

-- Every integer between the extrema is attainable, even with unequal caps.
theorem sharp (n r0 r1 e0 e1 d : Int)
    (a : 0 ≤ r0) (b : r0 ≤ n) (c : 0 ≤ r1) (f : r1 ≤ n)
    (g : 0 ≤ e0) (h : 0 ≤ e1) :
    (∃ x y, fits n r0 e0 x ∧ fits n r1 e1 y ∧ y-x = d) ↔
    low n r0 r1 e0 e1 ≤ d ∧ d ≤ high n r0 r1 e0 e1 := by
  unfold fits low high
  constructor
  · rintro ⟨x,y,hx,hy,hd⟩
    omega
  · intro hd
    let x := max (max 0 (r0-e0)) (max 0 (r1-e1) - d)
    refine ⟨x, x+d, ?_⟩
    unfold x
    omega

theorem boundaries (e : Int) (h : 0 ≤ e) :
    (0 < low 10 2 8 e e ↔ e < 3) ∧
    (2 < low 10 2 8 e e ↔ e < 2) ∧
    (0 < low 10 2 8 0 e ↔ e < 6) := by
  unfold low
  omega

#print axioms indistinguishable
#print axioms classifier_fails
#print axioms fixed_points
#print axioms effects
#print axioms sharp
#print axioms boundaries
end Fulfillment
