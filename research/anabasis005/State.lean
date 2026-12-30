import Std

namespace Invention

inductive Cmd | a | b | c deriving DecidableEq
open Cmd

def out (s : Bool) : Cmd → Bool
  | a => false
  | b => true
  | c => s

def step (s : Bool) : Cmd → Bool
  | a => s
  | b => !s
  | c => false

def trace (s : Bool) : List Cmd → List Bool
  | [] => []
  | x :: xs => out s x :: trace (step s x) xs

def state (w : List Cmd) := w.foldl step false

/-- The two observed rows and their successors' replies to C identify every cell.
    States are named by Booleans with the reset fixed to false. -/
theorem identified (o t : Bool → Cmd → Bool)
    (root : ∀ x, o false x = out false x)
    (afterB : ∀ x, o (t false b) x = out true x)
    (probe : ∀ x, o (t false x) c = step false x)
    (probeB : ∀ x, o (t (t false b) x) c = step true x) :
    o = out ∧ t = step := by
  have hb : t false b = true := by
    cases h : t false b
    · have bad := afterB c
      rw [h, root] at bad
      contradiction
    · rfl
  rw [hb] at afterB probeB
  have ho : o = out := by
    funext s x
    cases s
    · exact root x
    · exact afterB x
  refine ⟨ho, ?_⟩
  rw [ho] at probe probeB
  funext s x
  cases s
  · exact probe x
  · exact probeB x

/-- This one reply is a sufficient statistic for every future experiment. -/
theorem futures (u v : List Cmd) :
    (∀ w, trace (state u) w = trace (state v) w) ↔ state u = state v := by
  constructor
  · intro h
    simpa [trace, out] using h [c]
  · intro h w
    rw [h]

/-- Every exact encoding must separate two reachable histories. -/
theorem minimal {S : Type} (encode : List Cmd → S) (readout : S → Cmd → Bool)
    (correct : ∀ w x, readout (encode w) x = out (state w) x) :
    encode [] ≠ encode [b] := by
  intro eq
  have bad := correct [] c
  rw [eq, correct] at bad
  contradiction

def view (m : Nat) (w : List Cmd) :=
  (w.count a, w.count b, w.count c, w.drop (w.length - m),
   (trace false w).drop (w.length - m))

theorem holds (m : Nat) (s : Bool) :
    (List.replicate m a).foldl step s = s ∧
    trace s (List.replicate m a) = List.replicate m false := by
  induction m with
  | zero => exact ⟨rfl, rfl⟩
  | succ m ih => simp [List.replicate_succ, trace, step, out, ih.1, ih.2]

def left (m : Nat) := [b,c] ++ List.replicate m a
def right (m : Nat) := [c,b] ++ List.replicate m a

theorem twins (m : Nat) :
    view m (left m) = view m (right m) ∧
    out (state (left m)) c ≠ out (state (right m)) c := by
  have len : m + 1 + 1 - m = 2 := by omega
  constructor
  · simp [view, left, right, List.count_cons, trace, out, step, len,
          (holds m false).2, (holds m true).2]
  · simp [state, left, right, out, step, (holds m true).1, (holds m false).1]

theorem noWindow (m : Nat)
    (predict : (Nat × Nat × Nat × List Cmd × List Bool) → Cmd → Bool) :
    ¬ ∀ w, predict (view m w) c = out (state w) c := by
  intro h
  have eq := h (left m)
  rw [(twins m).1, h] at eq
  exact (twins m).2 eq.symm

def q : Cmd → Nat | a => 1 | b => 3 | c => 2
def odd (n : Nat) : Bool := decide (n % 2 = 1)

/-- k is in quarter units and y is a whole grid index. At a tie select even. -/
def nearest (k y : Nat) : Prop :=
  k ≤ 4*y + 2 ∧ 4*y ≤ k + 2 ∧ ((k = 4*y + 2 ∨ 4*y = k + 2) → y%2 = 0)

theorem grid (n y : Nat) (x : Cmd) :
    nearest (4*n + q x) y ↔ y = n + (out (odd n) x).toNat := by
  by_cases h : n % 2 = 1 <;> cases x <;> simp [odd, out, q, nearest, h] <;> omega

theorem update (n : Nat) (x : Cmd) :
    odd (n + (out (odd n) x).toNat) = step (odd n) x := by
  by_cases h : n % 2 = 1 <;> cases x <;> simp [odd, step, out, h] <;> omega

/-- The numeric specification makes a fresh nearest-grid choice at every step. -/
def valid : Nat → List Cmd → List Bool → Prop
  | _, [], [] => True
  | n, x :: xs, d :: ds =>
    nearest (4*n + q x) (n + d.toNat) ∧ valid (n + d.toNat) xs ds
  | _, _, _ => False

theorem refinement (xs : List Cmd) (n : Nat) (ds : List Bool) :
    valid n xs ds ↔ ds = trace (odd n) xs := by
  induction xs generalizing n ds with
  | nil => cases ds <;> simp [valid, trace]
  | cons x xs ih =>
    cases ds with
    | nil => simp [valid, trace]
    | cons d ds =>
      have eq : d.toNat = (out (odd n) x).toNat ↔ d = out (odd n) x := by
        cases d <;> cases out (odd n) x <;> decide
      simp only [valid, grid, Nat.add_left_cancel_iff, eq, trace, List.cons.injEq, ih]
      by_cases hd : d = out (odd n) x
      · rw [hd, update]
      · simp [hd]

-- Supplementary LeanDuet test. The left panel sees C vs BC.
-- The right panel sees BC vs BBC. Both use the reply after B.
theorem viaLeft (o t : Bool → Cmd → Bool)
    (l : o false c = false ∧ o (t false b) c = true)
    (_r : o (t false b) c = true ∧ o (t (t false b) b) c = false) :
    t false b = true := by
  cases e : t false b
  · have bad := l.2
    rw [e, l.1] at bad
    contradiction
  · rfl

theorem viaRight (o t : Bool → Cmd → Bool)
    (_l : o false c = false ∧ o (t false b) c = true)
    (r : o (t false b) c = true ∧ o (t (t false b) b) c = false) :
    t false b = true := by
  cases e : t false b
  · have bad := r.2
    rw [e, r.1] at bad
    contradiction
  · rfl

end Invention
