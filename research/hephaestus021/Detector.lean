import Init

namespace Closure.Detector

structure World where
  a : Nat
  b : Nat
  c : Nat
  d : Nat
deriving DecidableEq

def total (w : World) := w.a + w.b + w.c + w.d

def moment (w : World) := 4 + 3*w.a + 4*w.b + 5*w.c + 6*w.d

def A (w : World) := moment w ≤ 12

def Q (w : World) := 2 + total w ≤ 3+1 ∧ 3 ≤ 2 + total w + 1

theorem licenses (x : World) (hx : A x) : Q x := by
  unfold A moment at hx
  unfold Q total
  omega

abbrev Pair := Nat × Nat
structure Panel where
  u : Pair
  v : Pair
  w : Pair
  single : Nat

def signal (x : World) : Panel :=
  ⟨(x.a+x.b, x.c+x.d), (x.a+x.c, x.b+x.d), (x.a+x.d, x.b+x.c), x.a⟩

def diff (a b : Nat) := if a = b then 0 else 1
def pairCost (x y : Pair) := diff x.1 y.1 + diff x.2 y.2
def block (x y : Pair) := min 1 (pairCost x y)

def six (x y : Panel) := pairCost x.u y.u + pairCost x.v y.v + pairCost x.w y.w
def shared (x y : Panel) := block x.u y.u + block x.v y.v + block x.w y.w
def seven (x y : Panel) := six x y + diff x.single y.single
def groupedSeven (x y : Panel) := shared x y + diff x.single y.single

theorem diff_tri (x y z : Nat) : diff x y ≤ diff x z + diff y z := by
  unfold diff
  split <;> split <;> split <;> omega

theorem pair_tri (x y z : Pair) : pairCost x y ≤ pairCost x z + pairCost y z := by
  have := diff_tri x.1 y.1 z.1
  have := diff_tri x.2 y.2 z.2
  unfold pairCost
  omega

theorem block_tri (x y z : Pair) : block x y ≤ block x z + block y z := by
  have := pair_tri x y z
  unfold block
  omega

theorem shared_tri (x y z : Panel) : shared x y ≤ shared x z + shared y z := by
  have := block_tri x.u y.u z.u
  have := block_tri x.v y.v z.v
  have := block_tri x.w y.w z.w
  unfold shared
  omega

theorem seven_tri (x y z : Panel) : seven x y ≤ seven x z + seven y z := by
  have := pair_tri x.u y.u z.u
  have := pair_tri x.v y.v z.v
  have := pair_tri x.w y.w z.w
  have := diff_tri x.single y.single z.single
  unfold seven six
  omega

theorem pair_zero (x y : Pair) (h : pairCost x y = 0) :
    x.1 = y.1 ∧ x.2 = y.2 := by
  unfold pairCost diff at h
  split at h <;> split at h <;> omega

/-- Different totals disagree in each of the three complementary blocks. -/
theorem total_of_two (x y : World) (h : shared (signal x) (signal y) ≤ 2) :
    total x = total y := by
  unfold shared block at h
  have cases3 : pairCost (signal x).u (signal y).u = 0 ∨
      pairCost (signal x).v (signal y).v = 0 ∨
      pairCost (signal x).w (signal y).w = 0 := by omega
  unfold total
  rcases cases3 with hu | hv | hw
  · have eq := pair_zero _ _ hu
    simp only [signal] at eq
    omega
  · have eq := pair_zero _ _ hv
    simp only [signal] at eq
    omega
  · have eq := pair_zero _ _ hw
    simp only [signal] at eq
    omega

theorem six_decide (x y : World) (r : Panel)
    (hx : shared (signal x) r ≤ 1) (hy : shared (signal y) r ≤ 1) :
    Q x ↔ Q y := by
  have h := shared_tri (signal x) (signal y) r
  unfold Q
  rw [total_of_two x y (by omega)]

/-- For equal totals, a disagreement changes both members of a pair. -/
theorem double_change (x y : Pair) (same : x.1 + x.2 = y.1 + y.2) :
    x.1 = y.1 ∨ pairCost x y = 2 := by
  unfold pairCost diff
  split <;> split <;> omega

/-- All counts are unbounded naturals here. Neither the cap nor A
    participates in recovery. -/
theorem recover (x y : World) (h : seven (signal x) (signal y) ≤ 2) : x = y := by
  have small : shared (signal x) (signal y) ≤ 2 := by
    unfold seven six at h
    unfold shared block
    omega
  have ht := total_of_two x y small
  unfold total at ht
  have hu := double_change (signal x).u (signal y).u (by simp only [signal]; omega)
  have hv := double_change (signal x).v (signal y).v (by simp only [signal]; omega)
  have hw := double_change (signal x).w (signal y).w (by simp only [signal]; omega)
  unfold seven six at h
  have hs : x.a = y.a ∨ diff (signal x).single (signal y).single = 1 := by
    simp only [signal, diff]
    split <;> omega
  simp only [signal] at hu hv hw hs h
  have key : x.a = y.a ∧ x.b = y.b ∧ x.c = y.c ∧ x.d = y.d := by omega
  cases x
  cases y
  simp_all

theorem seven_recover (x y : World) (r : Panel)
    (hx : seven (signal x) r ≤ 1) (hy : seven (signal y) r ≤ 1) : x = y := by
  have := seven_tri (signal x) (signal y) r
  exact recover x y (by omega)

/-- A check on the one-error premise from a weaker two-error premise.
    Seeing a codeword certifies zero *reported* errors in this model. -/
theorem clean_audit (actual candidate : World)
    (outer : seven (signal actual) (signal candidate) ≤ 2) :
    seven (signal actual) (signal candidate) = 0 := by
  rw [recover _ _ outer]
  simp [seven, six, pairCost, diff]

def near : World := ⟨1,1,0,0⟩
def far : World := ⟨0,0,1,1⟩
def ambiguous : Panel := ⟨(2,2),(1,1),(1,1),0⟩
def reused : Panel := ⟨(2,0),(1,1),(1,1),0⟩
def deceptive : Panel := ⟨(0,3),(0,0),(0,0),0⟩

theorem decision_without_premise :
    six (signal near) ambiguous ≤ 1 ∧ six (signal far) ambiguous ≤ 1 ∧
    A near ∧ ¬ A far ∧ Q near ∧ Q far := by
  unfold A Q
  decide

theorem shared_attack :
    seven (signal near) reused ≤ 1 ∧ groupedSeven (signal far) reused ≤ 1 ∧
    ¬ A far ∧ (∀ x, seven (signal x) reused ≤ 1 → A x) := by
  have hn : seven (signal near) reused ≤ 1 := by decide
  refine ⟨hn, by decide, ?_, ?_⟩
  · unfold A
    decide
  · intro x hx
    rw [seven_recover x near reused hx hn]
    unfold A
    decide

theorem two_fault_attack :
    (∀ x, seven (signal x) deceptive ≤ 1 → Q x) ∧
    ∃ y, total y ≤ 4 ∧ seven (signal y) deceptive ≤ 2 ∧ ¬ Q y := by
  constructor
  · intro x hx
    rw [seven_recover x ⟨0,0,0,0⟩ deceptive hx (by decide)]
    unfold Q
    decide
  · refine ⟨⟨0,0,0,3⟩, ?_⟩
    unfold Q
    decide

#print axioms licenses
#print axioms diff_tri
#print axioms pair_tri
#print axioms block_tri
#print axioms shared_tri
#print axioms seven_tri
#print axioms pair_zero
#print axioms total_of_two
#print axioms six_decide
#print axioms double_change
#print axioms recover
#print axioms seven_recover
#print axioms clean_audit
#print axioms decision_without_premise
#print axioms shared_attack
#print axioms two_fault_attack

end Closure.Detector
