import Invariance

namespace Disambiguation
open Tree

-- Every possible case at an internal node pays the price of its check.
def total (m : Menu) : Tree → State → Option Nat
  | guess i, s => if s = [] ∨ s = [i] then some 0 else none
  | ask a l r, s => if s = [] then some 0 else do
    let p ← m[a]?
    let x ← total m l (branch s p false)
    let y ← total m r (branch s p true)
    return s.length * p.1 + x + y

-- Check a lowerSum bound on every reachable subproblem. Even repeated
-- experiments and experiments that cannot split a state are considered.
def validSum (m : Menu) (states : List State) (v : State → Nat) : Bool :=
  states.all fun s =>
    (s.length > 1 || v s == 0) &&
    m.all fun p =>
      let l := branch s p false
      let r := branch s p true
      states.contains l && states.contains r && v s <= s.length * p.1 + v l + v r

theorem lowerSum {m : Menu} {states : List State} {v : State → Nat}
    (ok : validSum m states v = true) (t : Tree) {s : State} {n : Nat}
    (hs : s ∈ states) (hc : total m t s = some n) : v s ≤ n := by
  induction t generalizing s n with
  | guess i =>
    have h := (Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok s hs)).1
    simp only [total] at hc
    split at hc
    · rename_i eq
      rcases eq with rfl | rfl <;> simp at h <;> simp [h]
    · contradiction
  | ask a l r ihl ihr =>
    have h := (Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok s hs)).2
    by_cases he : s = []
    · have hv := (Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok s hs)).1
      subst s
      simp at hv
      simp [hv]
    cases hp : m[a]? with
    | none => simp [total, he, hp] at hc
    | some p =>
      have step := List.all_eq_true.mp h p (List.mem_of_getElem? hp)
      simp only [Bool.and_eq_true, List.contains_iff_mem, decide_eq_true_eq] at step
      cases hl : total m l (branch s p false) with
      | none => simp [total, he, hp, hl] at hc
      | some x =>
        cases hr : total m r (branch s p true) with
        | none => simp [total, he, hp, hl, hr] at hc
        | some y =>
          simp [total, he, hp, hl, hr] at hc
          have left := ihl step.1.1 hl
          have right := ihr step.1.2 hr
          omega

def charge (m : Menu) (i : Nat) : Tree → Option Nat
  | guess j => if i = j then some 0 else none
  | ask a l r => do
    let p ← m[a]?
    let x ← if p.2.contains i then charge m i r else charge m i l
    return p.1 + x

def bills (m : Menu) (t : Tree) := start.mapM fun i => charge m i t

-- A budget test can separate any two unequal physical bills.
theorem budgetEquivalence {ι : Type} (x y : ι → Nat) :
    x = y ↔ ∀ i b, (x i ≤ b ↔ y i ≤ b) := by
  constructor
  · rintro rfl i b
    rfl
  · intro h
    funext i
    exact Nat.le_antisymm ((h i (y i)).mpr (Nat.le_refl _)) ((h i (x i)).mp (Nat.le_refl _))

end Disambiguation

namespace Disambiguation

def passes (m : Menu) (w t : Nat) : List Tree → Bool
  | [] => false
  | a :: rest =>
    cost m a start == some w && total m a start == some t &&
    (bills m a).isSome && rest.all fun b => bills m a == bills m b

end Disambiguation
