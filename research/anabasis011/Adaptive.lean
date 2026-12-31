import Std

namespace Becoming

abbrev Source := Fin 4
abbrev Load := Fin 3

def reacts (s : Source) (q : Load) : Bool := decide (q.val < s.val)

inductive Tree where
  | leaf (answer : Source)
  | probe (q : Load) (no yes : Tree)
open Tree

def depth : Tree → Nat
  | leaf _ => 0
  | probe _ l r => max (depth l) (depth r) + 1

-- Zero eliminates a source. One permits only truthful reports. Two
-- permits one future error. This budget belongs to the checker.
def update (s : Source) (q : Load) (report : Bool) (b : Nat) :=
  if reacts s q == report then b else b-1

def valid : Tree → Source → Nat → Bool
  | leaf a, s, b => b == 0 || a == s
  | probe q l r, s, b =>
    valid l s (update s q false b) && valid r s (update s q true b)

def wins (t : Tree) (errors : Nat) : Prop :=
  ∀ s : Source, valid t s (errors+1) = true

-- A live source needs one transcript if no error remains, and at
-- least n+1 if one remains, counting padded transcripts to depth n.
def weight (n b : Nat) := if b = 0 then 0 else if b = 1 then 1 else n+1

def mass (n : Nat) (b : Source → Nat) :=
  weight n (b 0) + weight n (b 1) + weight n (b 2) + weight n (b 3)

private theorem splitWeight (s : Source) (q : Load) (n b : Nat) :
    weight (n+1) b ≤ weight n (update s q false b) + weight n (update s q true b) := by
  cases e : reacts s q <;> simp [update, e, weight]
  all_goals repeat' first | omega | split

private theorem room (n : Nat) : n+1 ≤ 2^n := by
  induction n with
  | zero => decide
  | succ n ih => rw [Nat.pow_succ]; omega

private theorem leafWeight (s a : Source) (n b : Nat)
    (h : valid (leaf a) s b = true) :
    weight n b ≤ if a = s then n+1 else 0 := by
  simp [valid] at h
  rcases h with rfl | rfl
  · simp [weight]
  simp
  unfold weight
  repeat' first | omega | split

theorem capacity (t : Tree) (n : Nat) (b : Source → Nat)
    (limit : depth t ≤ n) (ok : ∀ s, valid t s (b s) = true) :
    mass n b ≤ 2^n := by
  induction t generalizing n b with
  | leaf a =>
    have h0 := leafWeight 0 a n _ (ok 0)
    have h1 := leafWeight 1 a n _ (ok 1)
    have h2 := leafWeight 2 a n _ (ok 2)
    have h3 := leafWeight 3 a n _ (ok 3)
    have choices : ∀ i : Source, i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 := by decide
    have h := room n
    unfold mass
    rcases choices a with hq | hq | hq | hq <;> subst a <;> simp at h0 h1 h2 h3 <;> omega
  | probe q l r il ir =>
    simp only [depth] at limit
    cases n with
    | zero => omega
    | succ n =>
      simp only [valid,Bool.and_eq_true] at ok
      have hl := il n (fun s => update s q false (b s)) (by omega) (fun s => (ok s).1)
      have hr := ir n (fun s => update s q true (b s)) (by omega) (fun s => (ok s).2)
      have h0 := splitWeight 0 q n (b 0)
      have h1 := splitWeight 1 q n (b 1)
      have h2 := splitWeight 2 q n (b 2)
      have h3 := splitWeight 3 q n (b 3)
      simp only [mass] at hl hr ⊢
      rw [Nat.pow_succ]
      omega

theorem adaptiveLower (t : Tree) (ok : wins t 1) : 5 ≤ depth t := by
  by_cases h : depth t ≤ 4
  · have b := capacity t 4 (fun _ => 2) h ok
    exact False.elim ((by decide : ¬ mass 4 (fun _ => 2) ≤ 2^4) b)
  · omega

theorem cleanLower (t : Tree) (ok : wins t 0) : 2 ≤ depth t := by
  by_cases h : depth t ≤ 1
  · have b := capacity t 1 (fun _ => 1) h ok
    exact False.elim ((by decide : ¬ mass 1 (fun _ => 1) ≤ 2^1) b)
  · omega

end Becoming
