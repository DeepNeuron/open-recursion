import Std

namespace Cave
inductive Key where
  | a | b
  deriving DecidableEq, Repr

abbrev Word := List Key

/-- Number of ways of deleting letters, preserving the indicated pattern. -/
def count : Word → Word → Nat
  | [], _ => 1
  | _::_, [] => 0
  | x::p, y::w => count (x::p) w + if x = y then count p w else 0

def same (k : Nat) (u v : Word) :=
  ∀ p : Word, p.length ≤ k → count p u = count p v

theorem snoc (x y : Key) (p w : Word) :
    count (p ++ [x]) (w ++ [y]) =
    count (p ++ [x]) w + if x = y then count p w else 0 := by
  induction w generalizing p with
  | nil =>
    cases p with
    | nil => simp [count]
    | cons i p =>
      have h : count (p ++ [x]) [] = 0 := by cases p <;> simp [count]
      simp [count, h]
  | cons j w ih =>
    cases p with
    | nil =>
      simp only [List.nil_append, List.cons_append]
      have e := ih []
      simp only [List.nil_append, count] at e ⊢
      rw [e]
      split <;> split <;> omega
    | cons i p =>
      simp only [List.cons_append]
      have e := ih (i::p)
      simp only [List.cons_append, count] at e ⊢
      rw [e, ih p]
      split <;> split <;> omega

theorem reversed (p w : Word) : count p.reverse w.reverse = count p w := by
  induction w generalizing p with
  | nil =>
    cases p with
    | nil => rfl
    | cons x p =>
      simp only [List.reverse_cons, List.reverse_nil]
      cases p.reverse <;> simp [count]
  | cons y w ih =>
    cases p with
    | nil => simp [count]
    | cons x p =>
      have e := ih (x::p)
      simp only [List.reverse_cons, snoc, ih, count] at e ⊢
      rw [e]

theorem prepend {u v : Word} {k : Nat} (h : same k u v) (w : Word) :
    same k (w ++ u) (w ++ v) := by
  induction w with
  | nil => exact h
  | cons i w ih =>
    intro p hp
    cases p with
    | nil => simp [count]
    | cons x p =>
      simp only [List.cons_append, count, ih (x::p) hp,
        ih p (by simp at hp; omega)]

theorem rev {u v : Word} {k : Nat} (h : same k u v) : same k u.reverse v.reverse := by
  intro p hp
  have hu := reversed p.reverse u
  have hv := reversed p.reverse v
  rw [List.reverse_reverse] at hu hv
  exact hu.trans ((h _ (by simpa using hp)).trans hv.symm)

theorem suffix {u v : Word} {k : Nat} (h : same k u v) (w : Word) :
    same k (u ++ w) (v ++ w) := by
  simpa using rev (prepend (rev h) w.reverse)

/-- At the next order, a common prefix preserves the difference in counts. -/
theorem gap {u v : Word} {k : Nat} (h : same k u v) (w p : Word)
    (hp : p.length ≤ k+1) :
    count p (w ++ u) + count p v = count p (w ++ v) + count p u := by
  induction w with
  | nil => simp [Nat.add_comm]
  | cons y w ih =>
    cases p with
    | nil => simp [count]
    | cons x p =>
      have t := prepend h w p (by simpa using hp)
      simp only [List.cons_append, count, t]
      omega

theorem swap {u v : Word} {k : Nat} (h : same k u v) :
    same (k+1) (u ++ v) (v ++ u) := by
  intro p hp
  have l := gap h u p hp
  have r := gap (rev h) u.reverse p.reverse (by simpa using hp)
  rw [← List.reverse_append, ← List.reverse_append] at r
  simp only [reversed] at r
  omega

end Cave
