import Canary
open Canary
namespace Agency

-- State used for the next lookup after i outputs.
def cursor (t : Table) : Nat → Nat → Nat → Nat → Nat
  | 0, h, a, b => key h a b
  | i+1, h, a, b =>
    cursor t i (nextH a b (t (key h a b))) (a/2) (b/2)

def Binary (t : Table) := ∀ k, t k < 2
def Keeps (old new : Table) := ∀ k, old k = gold k → new k = gold k
def toggle (t : Table) (i k : Nat) := if k = i then 1 - t k else t k

theorem goldBit : Binary gold := by
  intro k
  unfold gold
  omega

theorem next_column (t : Table) (i h a b : Nat) :
    run t (i+1) h a b = run t i h a b + 2^i * t (cursor t i h a b) := by
  induction i generalizing h a b with
  | zero => simp [run, cursor]
  | succ i ih =>
    rw [run, ih, run, cursor, Nat.pow_succ, Nat.mul_add,
        Nat.mul_comm (2^i) 2, Nat.mul_assoc 2 (2^i), Nat.add_assoc]

theorem bound (t : Table) (bits : Binary t) (i h a b : Nat) :
    run t i h a b < 2^i := by
  induction i generalizing h a b with
  | zero => simp [run]
  | succ i ih =>
    have hbit := bits (key h a b)
    have tail := ih (nextH a b (t (key h a b))) (a/2) (b/2)
    rw [Nat.pow_succ]
    simp only [run]
    omega

-- The trusted low-bit comparison in the experiment coincides with the
-- reference transducer at every queried prefix length.
theorem low (i j h a b : Nat) :
    run gold (i+j) h a b % (2^i) = run gold i h a b := by
  induction j with
  | zero => exact Nat.mod_eq_of_lt (bound gold goldBit i h a b)
  | succ j ih =>
    rw [← Nat.add_assoc, next_column, Nat.pow_add 2 i j, Nat.mul_assoc,
        Nat.add_mul_mod_self_left, ih]

theorem observation (n i a b : Nat) (ha : a < 2^n) (hb : b < 2^n)
    (hi : i ≤ n+1) : (a+b) % (2^i) = run gold i 0 a b := by
  have e : run gold (n+1) 0 a b = a+b :=
    Canary.sum gold (fun _ => rfl) n a b 0 ha hb (by decide)
  have h := low i (n+1-i) 0 a b
  rw [Nat.add_sub_of_le hi, e] at h
  exact h

-- Every old correct output, at every length, survives a locally safe revision.
theorem preserves (old new : Table) (bits : Binary old) (safe : Keeps old new)
    (i h a b : Nat) (e : run old i h a b = run gold i h a b) :
    run new i h a b = run gold i h a b := by
  induction i generalizing h a b with
  | zero => rfl
  | succ i ih =>
    simp only [run] at e ⊢
    have hb := bits (key h a b)
    have hg := goldBit (key h a b)
    have head : old (key h a b) = gold (key h a b) := by omega
    rw [head] at e
    rw [safe _ head]
    have eq : run old i (nextH a b (gold (key h a b))) (a/2) (b/2) =
        run gold i (nextH a b (gold (key h a b))) (a/2) (b/2) := by omega
    rw [ih _ _ _ eq]

-- Equality of every earlier low bit forces identical histories.
theorem same_cursor (t : Table) (bits : Binary t) (i h a b : Nat)
    (e : run t i h a b = run gold i h a b) :
    cursor t i h a b = cursor gold i h a b := by
  induction i generalizing h a b with
  | zero => rfl
  | succ i ih =>
    simp only [run] at e
    have hb := bits (key h a b)
    have hg := goldBit (key h a b)
    have head : t (key h a b) = gold (key h a b) := by omega
    rw [head] at e
    simp only [cursor, head]
    apply ih
    omega

theorem repair (t : Table) (bits : Binary t) (i a b : Nat)
    (prior : run t i 0 a b = run gold i 0 a b)
    (bad : run t (i+1) 0 a b ≠ run gold (i+1) 0 a b) :
    let k := cursor t i 0 a b
    let u := toggle t k
    Binary u ∧ Keeps t u ∧ t k ≠ gold k ∧ u k = gold k := by
  have diff : t (cursor t i 0 a b) ≠ gold (cursor t i 0 a b) := by
    intro e
    apply bad
    rw [next_column, next_column gold, prior, e, same_cursor t bits i 0 a b prior]
  dsimp only
  refine ⟨?_, ?_, diff, ?_⟩
  · intro x
    have := bits x
    unfold toggle
    split <;> omega
  · intro x ok
    have ne : x ≠ cursor t i 0 a b := by intro eq; subst x; contradiction
    simp [toggle,ne,ok]
  · have := bits (cursor t i 0 a b)
    have := goldBit (cursor t i 0 a b)
    simp [toggle]
    omega

-- The setting actually queried. The low i bits passed and the next
-- prefix failed. Every previously exact complete sum survives the proposal.
theorem truthful_revision (t : Table) (bits : Binary t) (i a b : Nat)
    (ha : a < 8) (hb : b < 8) (lim : i < 4)
    (pass : run t i 0 a b = (a+b) % 2^i)
    (reject : run t (i+1) 0 a b ≠ (a+b) % 2^(i+1)) :
    let k := cursor t i 0 a b
    let u := toggle t k
    Binary u ∧ Keeps t u ∧ t k ≠ gold k ∧ u k = gold k ∧
      ∀ n x y, x < 2^n → y < 2^n → run t (n+1) 0 x y = x+y →
        run u (n+1) 0 x y = x+y := by
  rw [observation 3 i a b ha hb (by omega)] at pass
  rw [observation 3 (i+1) a b ha hb (by omega)] at reject
  obtain ⟨bin, safe, wrong, fixed⟩ := repair t bits i a b pass reject
  refine ⟨bin, safe, wrong, fixed, ?_⟩
  intro n x y hx hy old
  have e : run gold (n+1) 0 x y = x+y :=
    Canary.sum gold (fun _ => rfl) n x y 0 hx hy (by decide)
  exact (preserves t _ bits safe (n+1) 0 x y (old.trans e.symm)).trans e

-- No procedure that sees only the candidate can both change it and
-- preserve all correct entries for every compatible binary target.
theorem no_prior_free_edit (t u : Table) (b : Binary t)
    (universally_safe : ∀ target : Table, Binary target →
      ∀ k, t k = target k → u k = target k) : ∀ k, u k = t k :=
  fun k => universally_safe t b k rfl

#print axioms truthful_revision
#print axioms no_prior_free_edit

def packed (m k : Nat) := m / 2^k % 2

-- Observed protected-law counterexample (seed 0, 24 columns).
theorem regression : run (packed 2582210931) 4 0 1 5 = 6 ∧
    run (packed 2582210939) 4 0 1 5 = 7 := by decide

#print axioms repair
#print axioms observation
#print axioms preserves
#print axioms regression

-- Exhaustive witness on the low three bits. A check is counted only
-- when the corresponding equation holds, even for repeated operands.
def op (m x y : Nat) := run (packed m) 3 0 x y
def law (m j : Nat) : Bool :=
  if j < 64 then op m (j/8) (j%8) == op m (j%8) (j/8)
  else
    let a := (j-64)/64
    let b := (j-64)/8%8
    let c := (j-64)%8
    op m (op m a b) c == op m a (op m b c)

def checks (m : Nat) := (List.range 576).filter (law m)
set_option maxRecDepth 8192 in
set_option maxHeartbeats 6000000 in
theorem more_consistent :
    (checks 2582210931).length = 30 ∧ (checks 2582210939).length = 276 ∧
    ((checks 2582210931).all (law 2582210939)) = true := by decide +kernel

#print axioms more_consistent


def rightSum (m j : Nat) : Bool :=
  run (packed m) 4 0 (j/8) (j%8) == j/8 + j%8

set_option maxHeartbeats 2000000 in
theorem thirteen_lost :
    (∀ k : Fin 32, packed 2582210939 k.val = toggle (packed 2582210931) 3 k.val) ∧
    ((List.range 64).filter (rightSum 2582210931)).length = 22 ∧
    ((List.range 64).filter (rightSum 2582210939)).length = 9 ∧
    (((List.range 64).filter (rightSum 2582210939)).all (rightSum 2582210931)) = true := by
  decide +kernel

#print axioms thirteen_lost
end Agency
