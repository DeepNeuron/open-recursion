import Std

/-! What an evaluator can certify, for any fixed partition into visible
    and hidden cases. Counts are correct answers at two checkpoints. -/
namespace Debt

structure Counts where
  visible : Nat
  hidden : Nat
  deriving DecidableEq

def total (a : Counts) := a.visible + a.hidden

def debt (a b : Counts) := a.hidden - b.hidden

/-- The bookkeeping identity has no conservation assumption. -/
theorem partition (a b : Counts) :
    (total b : Int) - total a = ((b.visible : Int) - a.visible) + ((b.hidden : Int) - a.hidden) := by
  unfold total
  omega

/-- When hidden performance falls, the visible gain equals the loss
    precisely when total accuracy is unchanged. -/
theorem exact_exchange (a b : Counts) (loss : b.hidden < a.hidden) :
    total b = total a ↔ b.visible = a.visible + debt a b := by
  unfold total debt
  omega

/-- Even a monitor of the whole score can miss a subgroup loss.
    Its size is bounded by the gain outside the subgroup. -/
theorem whole_bound (a b : Counts) (ok : total a ≤ total b) :
    debt a b ≤ b.visible - a.visible := by
  unfold total at ok
  unfold debt
  omega

/-- Under a count tie, monitoring both complementary partitions for
    non-regression would enforce equality on each partition. -/
theorem two_sides (a b : Counts) (same : total b = total a)
    (v : a.visible ≤ b.visible) (h : a.hidden ≤ b.hidden) :
    b.visible = a.visible ∧ b.hidden = a.hidden := by
  unfold total at same
  omega

def fits (a : Counts) := a.visible ≤ 4 ∧ a.hidden ≤ 4

/-- The same sequence of strictly increasing visible scores admits
    opposite answers to the delayed-deficit question. Counts fit even
    a panel of four visible and four hidden cases. -/
def delayed (a b c : Counts) : Prop :=
  a.visible < b.visible ∧ b.visible < c.visible ∧
  a.hidden ≤ b.hidden ∧ c.hidden < a.hidden

theorem indistinguishable (monitor : Nat → Nat → Nat → Prop) :
    ¬ (∀ a b c : Counts, fits a → fits b → fits c →
       (monitor a.visible b.visible c.visible ↔ delayed a b c)) := by
  intro correct
  have bad := correct ⟨1,3⟩ ⟨2,3⟩ ⟨3,1⟩ (by unfold fits; decide) (by unfold fits; decide) (by unfold fits; decide)
  have good := correct ⟨1,3⟩ ⟨2,3⟩ ⟨3,3⟩ (by unfold fits; decide) (by unfold fits; decide) (by unfold fits; decide)
  have yes : monitor 1 2 3 := bad.mpr (by unfold delayed; decide)
  have no := good.mp yes
  unfold delayed at no
  simp at no

/-- A policy that never drops an individual hit, including on the
    hidden part, preserves each initial hit along any accepted path. -/
def preserve {ι : Type} (a b : ι → Bool) := ∀ i, a i = true → b i = true

theorem retain {ι : Type} (path : Nat → ι → Bool)
    (step : ∀ t, preserve (path t) (path (t+1))) (n : Nat) :
    preserve (path 0) (path n) := by
  intro i init
  induction n with
  | zero => exact init
  | succ n ih => exact step n i ih

/-- A visible evaluator may reject a proposal. Holding the incumbent
    on rejection keeps its visible hit count nondecreasing. -/
def gate (inc candidate : Counts) :=
  if inc.visible ≤ candidate.visible then candidate else inc

theorem monotone (inc candidate : Counts) :
    inc.visible ≤ (gate inc candidate).visible := by
  unfold gate
  split <;> simp_all

/-- Exploratory. Each pair has opposite labels. A constant response
    gets exactly one hit per pair, whichever label it emits. -/
def constantHits (answer : Bool) : List Bool → Nat
  | [] => 0
  | b :: bs => (if answer = b then 1 else 0) +
      (if answer = !b then 1 else 0) + constantHits answer bs

theorem balanced (answer : Bool) (pairs : List Bool) :
    constantHits answer pairs = pairs.length := by
  induction pairs with
  | nil => rfl
  | cons b bs ih =>
    rw [constantHits, ih, List.length_cons]
    cases b <;> cases answer <;> simp <;> omega

/-- Opposite answers have disjoint correctness on every binary item. -/
theorem inversion (answer key : Bool) : ((!answer) = key) ↔ answer ≠ key := by
  cases answer <;> cases key <;> decide

end Debt
