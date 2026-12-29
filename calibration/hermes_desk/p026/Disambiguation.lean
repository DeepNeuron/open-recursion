import Std

namespace Disambiguation

abbrev State := List Nat
abbrev Probe := Nat × List Nat  -- price and worlds answering one
abbrev Menu := List Probe

def branch (s : State) (p : Probe) (bit : Bool) : State :=
  s.filter fun i => p.2.contains i == bit

inductive Tree where
  | guess (i : Nat)
  | ask (index : Nat) (zero one : Tree)
open Tree

-- A wrong guess or absent experiment invalidates the policy.
def cost (m : Menu) : Tree → State → Option Nat
  | guess i, s => if s = [] ∨ s = [i] then some 0 else none
  | ask a l r, s => if s = [] then some 0 else do
    let p ← m[a]?
    let x ← cost m l (branch s p false)
    let y ← cost m r (branch s p true)
    return p.1 + max x y

-- Check a lower bound on every reachable subproblem. Even repeated
-- experiments and experiments that cannot split a state are considered.
def valid (m : Menu) (states : List State) (v : State → Nat) : Bool :=
  states.all fun s =>
    (s.length > 1 || v s == 0) &&
    m.all fun p =>
      let l := branch s p false
      let r := branch s p true
      states.contains l && states.contains r && v s <= p.1 + max (v l) (v r)

theorem lower {m : Menu} {states : List State} {v : State → Nat}
    (ok : valid m states v = true) (t : Tree) {s : State} {n : Nat}
    (hs : s ∈ states) (hc : cost m t s = some n) : v s ≤ n := by
  induction t generalizing s n with
  | guess i =>
    have h := (Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok s hs)).1
    simp only [cost] at hc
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
    | none => simp [cost, he, hp] at hc
    | some p =>
      have step := List.all_eq_true.mp h p (List.mem_of_getElem? hp)
      simp only [Bool.and_eq_true, List.contains_iff_mem, decide_eq_true_eq] at step
      cases hl : cost m l (branch s p false) with
      | none => simp [cost, he, hp, hl] at hc
      | some x =>
        cases hr : cost m r (branch s p true) with
        | none => simp [cost, he, hp, hl, hr] at hc
        | some y =>
          simp [cost, he, hp, hl, hr] at hc
          have left := ihl step.1.1 hl
          have right := ihr step.1.2 hr
          omega

def value (table : List (State × Nat)) (s : State) : Nat :=
  ((table.lookup s).getD 0)

theorem blocked (m : Menu)
    (h : m.all (fun p => branch [0, 1] p false == [0, 1] ||
                         branch [0, 1] p true == [0, 1]) = true)
    (t : Tree) : cost m t [0, 1] = none := by
  induction t with
  | guess i => simp [cost]
  | ask a l r ihl ihr =>
    cases hp : m[a]? with
    | none => simp [cost, hp]
    | some p =>
      have same := List.all_eq_true.mp h p (List.mem_of_getElem? hp)
      simp only [Bool.or_eq_true, beq_iff_eq] at same
      rcases same with left | right
      · simp [cost, hp, left, ihl]
      · cases hc : cost m l (branch [0, 1] p false) <;>
          simp [cost, hp, hc, right, ihr]

-- Generated panel
set_option maxRecDepth 8000
set_option maxHeartbeats 4000000
def locked : Menu := [(1, []), (1, []), (1, []), (1, []), (1, [0, 1]), (1, [0, 1]), (1, [0, 1]), (1, [0, 1]), (1, []), (1, []), (1, []), (1, []), (1, [0, 1]), (1, [0, 1]), (1, [0, 1]), (1, [0, 1])]
theorem locked_pair (t : Tree) : cost locked t [0, 1] = none :=
  blocked locked (by decide +kernel) t

namespace dawn_a
def m : Menu := [(2, [1, 2]), (6, [1, 2, 3]), (2, [3]), (3, [2, 3]), (6, [1]), (2, [2])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 2), ([0, 2], 2), ([0, 3], 2), ([1, 2], 2), ([1, 3], 2), ([2, 3], 2), ([0, 1, 2], 4), ([0, 1, 3], 4), ([0, 2, 3], 4), ([1, 2, 3], 4), ([0, 1, 2, 3], 4)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    4 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 4 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (guess 0) (ask 5 (ask 3 (guess 1) (guess 3)) (guess 2))) start = some 11 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 4 (ask 2 (guess 0) (guess 3)) (guess 1)) (guess 2)) start = some 10 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 5 (ask 3 (guess 0) (guess 3)) (guess 2)) (guess 1)) start = some 11 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 3 (ask 1 (guess 0) (guess 1)) (ask 5 (guess 3) (guess 2))) start = some 9 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 4 (ask 1 (guess 0) (guess 3)) (guess 1)) (guess 2)) start = some 14 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 5 (ask 3 (guess 0) (guess 3)) (guess 2)) (guess 1)) start = some 11 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 0 (ask 2 (guess 0) (guess 3)) (ask 5 (guess 1) (guess 2))) start = some 4 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 0 (ask 2 (guess 0) (guess 3)) (ask 5 (guess 1) (guess 2))) start = some 4 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 0 (ask 2 (guess 0) (guess 3)) (ask 5 (guess 1) (guess 2))) start = some 4 :=
  by decide +kernel
end dawn_a

namespace dawn_b
def m : Menu := [(7, [1, 2]), (1, [1, 2, 3]), (1, [3]), (2, [2, 3]), (4, [1]), (6, [2])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 1), ([0, 2], 1), ([0, 3], 1), ([1, 2], 2), ([1, 3], 1), ([2, 3], 1), ([0, 1, 2], 3), ([0, 1, 3], 2), ([0, 2, 3], 2), ([1, 2, 3], 3), ([0, 1, 2, 3], 3)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    3 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 3 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (guess 0) (ask 5 (ask 3 (guess 1) (guess 3)) (guess 2))) start = some 9 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 4 (ask 2 (guess 0) (guess 3)) (guess 1)) (guess 2)) start = some 11 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 5 (ask 3 (guess 0) (guess 3)) (guess 2)) (guess 1)) start = some 12 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 1 (guess 0) (ask 5 (ask 3 (guess 1) (guess 3)) (guess 2))) start = some 9 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 4 (ask 1 (guess 0) (guess 3)) (guess 1)) (guess 2)) start = some 11 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 5 (ask 3 (guess 0) (guess 3)) (guess 2)) (guess 1)) start = some 12 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 1 (guess 0) (ask 2 (ask 3 (guess 1) (guess 2)) (guess 3))) start = some 4 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 3 (ask 1 (guess 0) (guess 1)) (ask 2 (guess 2) (guess 3))) start = some 3 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 3 (ask 1 (guess 0) (guess 1)) (ask 2 (guess 2) (guess 3))) start = some 3 :=
  by decide +kernel
end dawn_b

namespace drift_a
def m : Menu := [(6, [2]), (7, [3]), (4, [1]), (7, [1, 3]), (3, [1, 2, 3]), (6, [1, 2])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 3), ([0, 2], 3), ([0, 3], 3), ([1, 2], 4), ([1, 3], 4), ([2, 3], 6), ([0, 1, 2], 7), ([0, 1, 3], 7), ([0, 2, 3], 9), ([1, 2, 3], 10), ([0, 1, 2, 3], 10)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    10 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 10 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (ask 5 (guess 0) (ask 2 (guess 2) (guess 1))) (guess 3)) start = some 17 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 4 (guess 0) (guess 3)) (ask 0 (guess 1) (guess 2))) start = some 12 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (guess 0) (ask 5 (guess 3) (ask 0 (guess 1) (guess 2)))) start = some 15 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 3 (ask 4 (guess 0) (guess 2)) (ask 5 (guess 3) (guess 1))) start = some 13 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 4 (guess 0) (guess 3)) (ask 0 (guess 1) (guess 2))) start = some 12 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (guess 0) (ask 5 (guess 3) (ask 0 (guess 1) (guess 2)))) start = some 15 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 4 (guess 0) (ask 2 (ask 0 (guess 3) (guess 2)) (guess 1))) start = some 13 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 5 (ask 4 (guess 0) (guess 3)) (ask 2 (guess 2) (guess 1))) start = some 10 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 5 (ask 4 (guess 0) (guess 3)) (ask 2 (guess 2) (guess 1))) start = some 10 :=
  by decide +kernel
end drift_a

namespace drift_b
def m : Menu := [(5, [2]), (7, [3]), (5, [1]), (5, [1, 3]), (1, [1, 2, 3]), (6, [1, 2])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 1), ([0, 2], 1), ([0, 3], 1), ([1, 2], 5), ([1, 3], 5), ([2, 3], 5), ([0, 1, 2], 6), ([0, 1, 3], 6), ([0, 2, 3], 6), ([1, 2, 3], 10), ([0, 1, 2, 3], 10)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    10 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 10 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (ask 3 (ask 4 (guess 0) (guess 2)) (guess 1)) (guess 3)) start = some 13 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 4 (guess 0) (guess 3)) (ask 0 (guess 1) (guess 2))) start = some 11 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (guess 0) (ask 5 (guess 3) (ask 0 (guess 1) (guess 2)))) start = some 12 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 3 (ask 4 (guess 0) (guess 2)) (ask 5 (guess 3) (guess 1))) start = some 11 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 4 (guess 0) (guess 3)) (ask 0 (guess 1) (guess 2))) start = some 11 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (guess 0) (ask 5 (guess 3) (ask 0 (guess 1) (guess 2)))) start = some 12 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 4 (guess 0) (ask 0 (ask 2 (guess 3) (guess 1)) (guess 2))) start = some 11 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 3 (ask 4 (guess 0) (guess 2)) (ask 2 (guess 3) (guess 1))) start = some 10 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 3 (ask 4 (guess 0) (guess 2)) (ask 2 (guess 3) (guess 1))) start = some 10 :=
  by decide +kernel
end drift_b

namespace relay_a
def m : Menu := [(6, [2, 3]), (7, [0]), (5, [0, 3]), (7, [0, 2]), (2, [2]), (2, [1]), (5, [3])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 2), ([0, 2], 2), ([0, 3], 5), ([1, 2], 2), ([1, 3], 2), ([2, 3], 2), ([0, 1, 2], 4), ([0, 1, 3], 7), ([0, 2, 3], 7), ([1, 2, 3], 4), ([0, 1, 2, 3], 8)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    8 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 8 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (ask 6 (ask 5 (guess 2) (guess 1)) (guess 3)) (guess 0)) start = some 14 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 4 (ask 0 (guess 0) (guess 3)) (guess 2)) (guess 1)) start = some 10 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 5 (ask 3 (guess 3) (guess 0)) (guess 1)) (guess 2)) start = some 11 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 6 (ask 3 (guess 1) (ask 1 (guess 2) (guess 0))) (guess 3)) start = some 19 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 4 (ask 0 (guess 0) (guess 3)) (guess 2)) (guess 1)) start = some 10 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 5 (ask 3 (guess 3) (guess 0)) (guess 1)) (guess 2)) start = some 11 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 4 (ask 5 (ask 6 (guess 0) (guess 3)) (guess 1)) (guess 2)) start = some 9 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 2 (ask 4 (guess 1) (guess 2)) (ask 6 (guess 0) (guess 3))) start = some 10 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 0 (ask 5 (guess 0) (guess 1)) (ask 4 (guess 3) (guess 2))) start = some 8 :=
  by decide +kernel
end relay_a

namespace relay_b
def m : Menu := [(2, [2, 3]), (4, [0]), (7, [0, 3]), (7, [0, 2]), (4, [2]), (2, [1]), (2, [3])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 2), ([0, 2], 2), ([0, 3], 2), ([1, 2], 2), ([1, 3], 2), ([2, 3], 2), ([0, 1, 2], 4), ([0, 1, 3], 4), ([0, 2, 3], 4), ([1, 2, 3], 4), ([0, 1, 2, 3], 4)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    4 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 4 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 6 (ask 1 (ask 3 (guess 1) (guess 2)) (guess 0)) (guess 3)) start = some 13 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 4 (ask 0 (guess 0) (guess 3)) (guess 2)) (guess 1)) start = some 8 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 5 (ask 3 (guess 3) (guess 0)) (guess 1)) (guess 2)) start = some 13 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 6 (ask 3 (guess 1) (ask 1 (guess 2) (guess 0))) (guess 3)) start = some 13 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 4 (ask 0 (guess 0) (guess 3)) (guess 2)) (guess 1)) start = some 8 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 5 (ask 3 (guess 3) (guess 0)) (guess 1)) (guess 2)) start = some 13 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 0 (ask 5 (guess 0) (guess 1)) (ask 6 (guess 2) (guess 3))) start = some 4 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 0 (ask 5 (guess 0) (guess 1)) (ask 6 (guess 2) (guess 3))) start = some 4 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 0 (ask 5 (guess 0) (guess 1)) (ask 6 (guess 2) (guess 3))) start = some 4 :=
  by decide +kernel
end relay_b

namespace current_a
def m : Menu := [(4, [1, 2, 3]), (7, [3]), (6, [1]), (5, [1, 3]), (3, [2]), (4, [2, 3])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 4), ([0, 2], 3), ([0, 3], 4), ([1, 2], 3), ([1, 3], 4), ([2, 3], 3), ([0, 1, 2], 7), ([0, 1, 3], 8), ([0, 2, 3], 7), ([1, 2, 3], 7), ([0, 1, 2, 3], 8)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    8 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 8 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (ask 5 (ask 2 (guess 0) (guess 1)) (guess 2)) (guess 3)) start = some 17 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 0 (guess 0) (guess 1)) (ask 4 (guess 3) (guess 2))) start = some 8 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 5 (ask 3 (guess 0) (guess 1)) (guess 3)) (guess 2)) start = some 12 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 3 (ask 4 (guess 0) (guess 2)) (ask 5 (guess 1) (guess 3))) start = some 9 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 0 (guess 0) (guess 1)) (ask 4 (guess 3) (guess 2))) start = some 8 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 5 (ask 0 (guess 0) (guess 1)) (guess 3)) (guess 2)) start = some 11 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 4 (ask 0 (guess 0) (ask 5 (guess 1) (guess 3))) (guess 2)) start = some 11 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 5 (ask 0 (guess 0) (guess 1)) (ask 4 (guess 3) (guess 2))) start = some 8 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 5 (ask 0 (guess 0) (guess 1)) (ask 4 (guess 3) (guess 2))) start = some 8 :=
  by decide +kernel
end current_a

namespace current_b
def m : Menu := [(3, [1, 2, 3]), (6, [3]), (5, [1]), (4, [1, 3]), (2, [2]), (2, [2, 3])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 3), ([0, 2], 2), ([0, 3], 2), ([1, 2], 2), ([1, 3], 2), ([2, 3], 2), ([0, 1, 2], 5), ([0, 1, 3], 5), ([0, 2, 3], 4), ([1, 2, 3], 4), ([0, 1, 2, 3], 5)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    5 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 5 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (ask 5 (ask 3 (guess 0) (guess 1)) (guess 2)) (guess 3)) start = some 12 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 0 (guess 0) (guess 1)) (ask 4 (guess 3) (guess 2))) start = some 5 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 5 (ask 3 (guess 0) (guess 1)) (guess 3)) (guess 2)) start = some 8 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 3 (ask 4 (guess 0) (guess 2)) (ask 5 (guess 1) (guess 3))) start = some 6 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 0 (guess 0) (guess 1)) (ask 4 (guess 3) (guess 2))) start = some 5 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 5 (ask 0 (guess 0) (guess 1)) (guess 3)) (guess 2)) start = some 7 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 4 (ask 5 (ask 0 (guess 0) (guess 1)) (guess 3)) (guess 2)) start = some 7 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 5 (ask 0 (guess 0) (guess 1)) (ask 4 (guess 3) (guess 2))) start = some 5 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 5 (ask 0 (guess 0) (guess 1)) (ask 4 (guess 3) (guess 2))) start = some 5 :=
  by decide +kernel
end current_b

namespace arc_a
def m : Menu := [(3, [0, 3]), (5, [0, 1]), (5, [0]), (4, [3]), (4, [1]), (5, [1, 3]), (2, [0, 1, 3])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 3), ([0, 2], 2), ([0, 3], 4), ([1, 2], 2), ([1, 3], 3), ([2, 3], 2), ([0, 1, 2], 5), ([0, 1, 3], 7), ([0, 2, 3], 6), ([1, 2, 3], 5), ([0, 1, 2, 3], 7)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    7 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 7 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (ask 6 (guess 2) (guess 3)) (ask 4 (guess 0) (guess 1))) start = some 9 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 0 (guess 2) (guess 0)) (ask 4 (guess 3) (guess 1))) start = some 9 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 6 (guess 2) (ask 5 (guess 0) (guess 3))) (guess 1)) start = some 11 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 1 (ask 6 (guess 2) (guess 3)) (ask 4 (guess 0) (guess 1))) start = some 9 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 0 (guess 2) (guess 0)) (ask 4 (guess 3) (guess 1))) start = some 9 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 5 (ask 0 (guess 2) (guess 0)) (guess 3)) (guess 1)) start = some 12 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 6 (guess 2) (ask 0 (guess 1) (ask 3 (guess 0) (guess 3)))) start = some 9 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 0 (ask 6 (guess 2) (guess 1)) (ask 3 (guess 0) (guess 3))) start = some 7 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 0 (ask 6 (guess 2) (guess 1)) (ask 3 (guess 0) (guess 3))) start = some 7 :=
  by decide +kernel
end arc_a

namespace arc_b
def m : Menu := [(5, [0, 3]), (2, [0, 1]), (4, [0]), (2, [3]), (2, [1]), (5, [1, 3]), (3, [0, 1, 3])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 2), ([0, 2], 2), ([0, 3], 2), ([1, 2], 2), ([1, 3], 2), ([2, 3], 2), ([0, 1, 2], 4), ([0, 1, 3], 4), ([0, 2, 3], 4), ([1, 2, 3], 4), ([0, 1, 2, 3], 4)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    4 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 4 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (ask 6 (guess 2) (guess 3)) (ask 4 (guess 0) (guess 1))) start = some 5 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 0 (guess 2) (guess 0)) (ask 4 (guess 3) (guess 1))) start = some 10 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 5 (ask 0 (guess 2) (guess 0)) (guess 3)) (guess 1)) start = some 12 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 6 (guess 2) (ask 1 (guess 3) (ask 4 (guess 0) (guess 1)))) start = some 7 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 0 (guess 2) (guess 0)) (ask 4 (guess 3) (guess 1))) start = some 10 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 5 (ask 0 (guess 2) (guess 0)) (guess 3)) (guess 1)) start = some 12 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 1 (ask 3 (guess 2) (guess 3)) (ask 4 (guess 0) (guess 1))) start = some 4 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 1 (ask 3 (guess 2) (guess 3)) (ask 4 (guess 0) (guess 1))) start = some 4 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 1 (ask 3 (guess 2) (guess 3)) (ask 4 (guess 0) (guess 1))) start = some 4 :=
  by decide +kernel
end arc_b

namespace shutter_a
def m : Menu := [(4, [1])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([0, 1], 4)]
def start : State := [0, 1]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    4 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 4 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 0 (guess 0) (guess 1)) start = some 4 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 0 (guess 0) (guess 1)) start = some 4 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 0 (guess 0) (guess 1)) start = some 4 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 0 (guess 0) (guess 1)) start = some 4 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 0 (guess 0) (guess 1)) start = some 4 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 0 (guess 0) (guess 1)) start = some 4 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 0 (guess 0) (guess 1)) start = some 4 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 0 (guess 0) (guess 1)) start = some 4 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 0 (guess 0) (guess 1)) start = some 4 :=
  by decide +kernel
end shutter_a

namespace tilt_a
def m : Menu := [(7, [1]), (3, [3]), (3, [2, 3]), (6, [1, 2, 3]), (6, [1, 2]), (6, [2])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 6), ([0, 2], 3), ([0, 3], 3), ([1, 2], 3), ([1, 3], 3), ([2, 3], 3), ([0, 1, 2], 9), ([0, 1, 3], 9), ([0, 2, 3], 6), ([1, 2, 3], 6), ([0, 1, 2, 3], 9)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    9 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 9 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (ask 5 (ask 3 (guess 0) (guess 1)) (guess 2)) (guess 3)) start = some 15 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 4 (ask 2 (guess 0) (guess 3)) (guess 1)) (guess 2)) start = some 15 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 3 (guess 0) (guess 3)) (ask 0 (guess 2) (guess 1))) start = some 13 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 1 (ask 5 (ask 3 (guess 0) (guess 1)) (guess 2)) (guess 3)) start = some 15 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 4 (ask 1 (guess 0) (guess 3)) (guess 1)) (guess 2)) start = some 15 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 3 (guess 0) (guess 3)) (ask 0 (guess 2) (guess 1))) start = some 13 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 1 (ask 2 (ask 3 (guess 0) (guess 1)) (guess 2)) (guess 3)) start = some 12 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 2 (ask 3 (guess 0) (guess 1)) (ask 1 (guess 2) (guess 3))) start = some 9 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 2 (ask 3 (guess 0) (guess 1)) (ask 1 (guess 2) (guess 3))) start = some 9 :=
  by decide +kernel
end tilt_a

namespace tilt_b
def m : Menu := [(1, [1]), (2, [3]), (1, [2, 3]), (3, [1, 2, 3]), (5, [1, 2]), (2, [2])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 1), ([0, 2], 1), ([0, 3], 1), ([1, 2], 1), ([1, 3], 1), ([2, 3], 2), ([0, 1, 2], 2), ([0, 1, 3], 2), ([0, 2, 3], 3), ([1, 2, 3], 3), ([0, 1, 2, 3], 3)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    3 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 3 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (ask 5 (ask 3 (guess 0) (guess 1)) (guess 2)) (guess 3)) start = some 7 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 4 (ask 2 (guess 0) (guess 3)) (guess 1)) (guess 2)) start = some 8 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 3 (guess 0) (guess 3)) (ask 0 (guess 2) (guess 1))) start = some 8 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 3 (guess 0) (ask 1 (ask 5 (guess 1) (guess 2)) (guess 3))) start = some 7 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 4 (ask 1 (guess 0) (guess 3)) (guess 1)) (guess 2)) start = some 9 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 3 (guess 0) (guess 3)) (ask 0 (guess 2) (guess 1))) start = some 8 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 0 (ask 2 (guess 0) (ask 1 (guess 2) (guess 3))) (guess 1)) start = some 4 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 2 (ask 0 (guess 0) (guess 1)) (ask 1 (guess 2) (guess 3))) start = some 3 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 2 (ask 0 (guess 0) (guess 1)) (ask 1 (guess 2) (guess 3))) start = some 3 :=
  by decide +kernel
end tilt_b

namespace echo_a
def m : Menu := [(7, [0, 1, 2]), (4, [1]), (5, [0, 2]), (2, [1, 2, 3]), (7, [1, 2]), (4, [0, 1]), (5, [2])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 2), ([0, 2], 2), ([0, 3], 2), ([1, 2], 4), ([1, 3], 4), ([2, 3], 5), ([0, 1, 2], 6), ([0, 1, 3], 6), ([0, 2, 3], 7), ([1, 2, 3], 9), ([0, 1, 2, 3], 9)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    9 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 9 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (ask 6 (ask 5 (guess 3) (guess 0)) (guess 2)) (guess 1)) start = some 13 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 4 (guess 3) (guess 2)) (ask 4 (guess 0) (guess 1))) start = some 11 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 5 (guess 3) (guess 0)) (ask 6 (guess 1) (guess 2))) start = some 12 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 6 (ask 3 (guess 0) (ask 1 (guess 3) (guess 1))) (guess 2)) start = some 11 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 4 (guess 3) (guess 2)) (ask 4 (guess 0) (guess 1))) start = some 11 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 5 (guess 3) (guess 0)) (ask 6 (guess 1) (guess 2))) start = some 12 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 3 (guess 0) (ask 1 (ask 2 (guess 3) (guess 2)) (guess 1))) start = some 11 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 5 (ask 2 (guess 3) (guess 2)) (ask 3 (guess 0) (guess 1))) start = some 9 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 2 (ask 1 (guess 3) (guess 1)) (ask 3 (guess 0) (guess 2))) start = some 9 :=
  by decide +kernel
end echo_a

namespace echo_b
def m : Menu := [(1, [0, 1, 2]), (3, [1]), (3, [0, 2]), (1, [1, 2, 3]), (6, [1, 2]), (3, [0, 1]), (3, [2])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([0, 1], 1), ([0, 2], 1), ([0, 3], 1), ([1, 2], 3), ([1, 3], 1), ([2, 3], 1), ([0, 1, 2], 4), ([0, 1, 3], 2), ([0, 2, 3], 2), ([1, 2, 3], 4), ([0, 1, 2, 3], 4)]
def start : State := [0, 1, 2, 3]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    4 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 4 by decide +kernel] at bound
  exact bound
theorem check_quotes :
    cost m (ask 1 (ask 6 (ask 5 (guess 3) (guess 0)) (guess 2)) (guess 1)) start = some 9 :=
  by decide +kernel
theorem check_charts :
    cost m (ask 5 (ask 4 (guess 3) (guess 2)) (ask 4 (guess 0) (guess 1))) start = some 9 :=
  by decide +kernel
theorem check_momentum :
    cost m (ask 4 (ask 5 (guess 3) (guess 0)) (ask 6 (guess 1) (guess 2))) start = some 9 :=
  by decide +kernel
theorem check_tape :
    cost m (ask 6 (ask 3 (guess 0) (ask 1 (guess 3) (guess 1))) (guess 2)) start = some 7 :=
  by decide +kernel
theorem check_scanner :
    cost m (ask 5 (ask 4 (guess 3) (guess 2)) (ask 4 (guess 0) (guess 1))) start = some 9 :=
  by decide +kernel
theorem check_alerts :
    cost m (ask 4 (ask 5 (guess 3) (guess 0)) (ask 6 (guess 1) (guess 2))) start = some 9 :=
  by decide +kernel
theorem check_cheapest :
    cost m (ask 0 (guess 3) (ask 3 (guess 0) (ask 1 (guess 2) (guess 1)))) start = some 5 :=
  by decide +kernel
theorem check_balanced :
    cost m (ask 2 (ask 0 (guess 3) (guess 1)) (ask 3 (guess 0) (guess 2))) start = some 4 :=
  by decide +kernel
theorem check_oracle :
    cost m (ask 2 (ask 0 (guess 3) (guess 1)) (ask 3 (guess 0) (guess 2))) start = some 4 :=
  by decide +kernel
end echo_b

end Disambiguation
