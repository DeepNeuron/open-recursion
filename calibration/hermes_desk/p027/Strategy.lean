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


-- A row is one arm in seat order. Each entry indexes a compiled decision
-- tree. An absent tree, illegal experiment or wrong diagnosis gives none.
def replay (m : Menu) (bank : List Tree) (indices : List (List Nat)) :=
  indices.map fun row => row.map fun i =>
    (bank[i]?).bind fun t => cost m t [0,1,2,3,4]

-- Unique minima survive changes of labels when candidate scores are
-- preserved. For different winners each must tie the other on score.
theorem changedWinner {a b a' b' : Nat} (ha : a ≤ b) (hb : b' ≤ a')
    (first : a = a') (second : b = b') : a = b := by omega

set_option maxRecDepth 8000
set_option maxHeartbeats 8000000
-- Arm order: opening, private, shared, scrambled.
-- Seat order: quotes, charts, momentum, tape, scanner, alerts.


namespace ward_a_plain
def m : Menu := [(6, [0, 1]), (9, [0, 2]), (3, [0, 3]), (2, [0, 4]), (6, [1]), (2, [2]), (9, [3])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 2), ([0, 2], 2), ([0, 3], 2), ([0, 4], 3), ([1, 2], 2), ([1, 3], 3), ([1, 4], 2), ([2, 3], 2), ([2, 4], 2), ([3, 4], 2), ([0, 1, 4], 5), ([0, 2, 4], 5), ([0, 3, 4], 5), ([1, 2, 3], 5), ([1, 2, 4], 4), ([1, 3, 4], 5), ([2, 3, 4], 4), ([0, 1, 2, 4], 5), ([0, 1, 3, 4], 5), ([0, 2, 3, 4], 5), ([0, 1, 2, 3, 4], 7)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    7 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 7 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 2 (ask 3 (ask 5 (guess 1) (guess 2)) (guess 4)) (ask 3 (guess 3) (guess 0))) start = some 7 :=
  by decide +kernel
def bank : List Tree := [
  (ask 3 (ask 5 (ask 2 (guess 1) (guess 3)) (guess 2)) (ask 2 (guess 4) (guess 0))),
  (ask 5 (ask 3 (ask 2 (guess 1) (guess 3)) (ask 2 (guess 4) (guess 0))) (guess 2)),
  (ask 5 (ask 2 (ask 3 (guess 1) (guess 4)) (ask 3 (guess 3) (guess 0))) (guess 2)),
  (ask 2 (ask 3 (ask 5 (guess 1) (guess 2)) (guess 4)) (ask 3 (guess 3) (guess 0)))]
def indices : List (List Nat) := [[1, 2, 3, 3, 3, 0], [2, 2, 0, 2, 2, 0], [2, 1, 0, 2, 2, 0], [2, 1, 0, 2, 2, 0]]
def prices : List (List Nat) := [[7, 7, 7, 7, 7, 7], [7, 7, 7, 7, 7, 7], [7, 7, 7, 7, 7, 7], [7, 7, 7, 7, 7, 7]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end ward_a_plain

namespace ward_a_shuffle
def m : Menu := [(3, [1, 2]), (2, [4]), (2, [2, 3]), (9, [2, 4]), (6, [0, 2]), (6, [0]), (9, [1])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 3), ([0, 2], 2), ([0, 3], 2), ([0, 4], 2), ([1, 2], 2), ([1, 3], 2), ([1, 4], 2), ([2, 3], 3), ([2, 4], 2), ([3, 4], 2), ([0, 1, 3], 5), ([0, 1, 4], 5), ([0, 2, 3], 5), ([0, 3, 4], 4), ([1, 2, 3], 5), ([1, 3, 4], 4), ([2, 3, 4], 5), ([0, 1, 2, 3], 5), ([0, 2, 3, 4], 5), ([1, 2, 3, 4], 5), ([0, 1, 2, 3, 4], 7)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    7 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 7 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 0 (ask 1 (ask 2 (guess 0) (guess 3)) (guess 4)) (ask 2 (guess 1) (guess 2))) start = some 7 :=
  by decide +kernel
def bank : List Tree := [
  (ask 1 (ask 2 (ask 0 (guess 0) (guess 1)) (ask 0 (guess 3) (guess 2))) (guess 4)),
  (ask 1 (ask 0 (ask 2 (guess 0) (guess 3)) (ask 2 (guess 1) (guess 2))) (guess 4)),
  (ask 0 (ask 1 (ask 2 (guess 0) (guess 3)) (guess 4)) (ask 2 (guess 1) (guess 2))),
  (ask 2 (ask 1 (ask 0 (guess 0) (guess 1)) (guess 4)) (ask 0 (guess 3) (guess 2)))]
def indices : List (List Nat) := [[0, 1, 2, 2, 2, 3], [1, 1, 0, 1, 1, 0], [1, 0, 0, 1, 1, 0], [1, 0, 0, 1, 1, 0]]
def prices : List (List Nat) := [[7, 7, 7, 7, 7, 7], [7, 7, 7, 7, 7, 7], [7, 7, 7, 7, 7, 7], [7, 7, 7, 7, 7, 7]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end ward_a_shuffle

namespace ward_b_plain
def m : Menu := [(8, [0, 1]), (5, [0, 2]), (7, [0, 3]), (7, [0, 4]), (5, [1]), (8, [2]), (3, [3])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 5), ([0, 2], 7), ([0, 3], 3), ([0, 4], 5), ([1, 2], 5), ([1, 3], 3), ([1, 4], 5), ([2, 3], 3), ([2, 4], 5), ([3, 4], 3), ([0, 1, 4], 10), ([0, 2, 4], 12), ([0, 3, 4], 8), ([1, 2, 3], 8), ([1, 2, 4], 10), ([1, 3, 4], 8), ([2, 3, 4], 8), ([0, 1, 2, 4], 12), ([0, 1, 3, 4], 12), ([0, 2, 3, 4], 12), ([0, 1, 2, 3, 4], 13)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    13 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 13 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 1 (ask 4 (ask 6 (guess 4) (guess 3)) (guess 1)) (ask 2 (guess 2) (guess 0))) start = some 13 :=
  by decide +kernel
def bank : List Tree := [
  (ask 6 (ask 1 (ask 4 (guess 4) (guess 1)) (ask 2 (guess 2) (guess 0))) (guess 3)),
  (ask 6 (ask 4 (ask 1 (guess 4) (ask 2 (guess 2) (guess 0))) (guess 1)) (guess 3)),
  (ask 4 (ask 6 (ask 2 (ask 1 (guess 4) (guess 2)) (guess 0)) (guess 3)) (guess 1)),
  (ask 4 (ask 6 (ask 1 (guess 4) (ask 2 (guess 2) (guess 0))) (guess 3)) (guess 1)),
  (ask 1 (ask 6 (ask 4 (guess 4) (guess 1)) (guess 3)) (ask 2 (guess 2) (guess 0))),
  (ask 1 (ask 4 (ask 6 (guess 4) (guess 3)) (guess 1)) (ask 2 (guess 2) (guess 0)))]
def indices : List (List Nat) := [[1, 2, 3, 3, 2, 4], [2, 2, 1, 3, 2, 1], [3, 1, 1, 3, 2, 1], [3, 1, 1, 3, 2, 1]]
def prices : List (List Nat) := [[20, 20, 20, 20, 20, 13], [20, 20, 20, 20, 20, 20], [20, 20, 20, 20, 20, 20], [20, 20, 20, 20, 20, 20]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end ward_b_plain

namespace ward_b_shuffle
def m : Menu := [(7, [1, 2]), (8, [4]), (7, [2, 3]), (5, [2, 4]), (8, [0, 2]), (5, [0]), (3, [1])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 3), ([0, 2], 5), ([0, 3], 5), ([0, 4], 5), ([1, 2], 3), ([1, 3], 3), ([1, 4], 3), ([2, 3], 5), ([2, 4], 7), ([3, 4], 5), ([0, 1, 3], 8), ([0, 1, 4], 8), ([0, 2, 3], 10), ([0, 3, 4], 10), ([1, 2, 3], 8), ([1, 3, 4], 8), ([2, 3, 4], 12), ([0, 1, 2, 3], 12), ([0, 2, 3, 4], 12), ([1, 2, 3, 4], 12), ([0, 1, 2, 3, 4], 13)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    13 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 13 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 3 (ask 5 (ask 6 (guess 3) (guess 1)) (guess 0)) (ask 0 (guess 4) (guess 2))) start = some 13 :=
  by decide +kernel
def bank : List Tree := [
  (ask 6 (ask 3 (ask 5 (guess 3) (guess 0)) (ask 0 (guess 4) (guess 2))) (guess 1)),
  (ask 6 (ask 5 (ask 3 (guess 3) (ask 0 (guess 4) (guess 2))) (guess 0)) (guess 1)),
  (ask 5 (ask 6 (ask 0 (ask 3 (guess 3) (guess 4)) (guess 2)) (guess 1)) (guess 0)),
  (ask 3 (ask 6 (ask 5 (guess 3) (guess 0)) (guess 1)) (ask 0 (guess 4) (guess 2))),
  (ask 3 (ask 5 (ask 6 (guess 3) (guess 1)) (guess 0)) (ask 0 (guess 4) (guess 2)))]
def indices : List (List Nat) := [[1, 2, 2, 2, 2, 3], [2, 2, 1, 2, 2, 1], [2, 1, 1, 2, 2, 1], [2, 1, 1, 2, 2, 1]]
def prices : List (List Nat) := [[20, 20, 20, 20, 20, 13], [20, 20, 20, 20, 20, 20], [20, 20, 20, 20, 20, 20], [20, 20, 20, 20, 20, 20]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end ward_b_shuffle

namespace imaging_a_plain
def m : Menu := [(7, [0, 1]), (9, [1, 2]), (9, [2, 3]), (8, [3, 4]), (1, [0]), (6, [2]), (3, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 1), ([0, 3], 1), ([0, 4], 1), ([1, 2], 6), ([1, 3], 7), ([1, 4], 3), ([2, 3], 6), ([3, 4], 3), ([0, 1, 2], 7), ([0, 1, 3], 8), ([0, 1, 4], 4), ([0, 3, 4], 4), ([1, 2, 3], 13), ([1, 3, 4], 10), ([2, 3, 4], 9), ([0, 1, 2, 3], 13), ([0, 1, 3, 4], 10), ([1, 2, 3, 4], 14), ([0, 1, 2, 3, 4], 15)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    15 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 15 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 1 (ask 4 (ask 6 (guess 3) (guess 4)) (guess 0)) (ask 5 (guess 1) (guess 2))) start = some 15 :=
  by decide +kernel
def bank : List Tree := [
  (ask 4 (ask 6 (ask 5 (ask 0 (guess 3) (guess 1)) (guess 2)) (guess 4)) (guess 0)),
  (ask 6 (ask 5 (ask 0 (guess 3) (ask 4 (guess 1) (guess 0))) (guess 2)) (guess 4)),
  (ask 4 (ask 5 (ask 0 (ask 6 (guess 3) (guess 4)) (guess 1)) (guess 2)) (guess 0)),
  (ask 0 (ask 6 (ask 5 (guess 3) (guess 2)) (guess 4)) (ask 4 (guess 1) (guess 0))),
  (ask 1 (ask 4 (ask 6 (guess 3) (guess 4)) (guess 0)) (ask 5 (guess 1) (guess 2)))]
def indices : List (List Nat) := [[0, 1, 2, 2, 1, 0], [1, 1, 0, 2, 1, 0], [2, 0, 0, 2, 1, 0], [2, 0, 0, 2, 1, 0]]
def prices : List (List Nat) := [[17, 17, 17, 17, 17, 17], [17, 17, 17, 17, 17, 17], [17, 17, 17, 17, 17, 17], [17, 17, 17, 17, 17, 17]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end imaging_a_plain

namespace imaging_a_shuffle
def m : Menu := [(9, [0, 2]), (3, [1]), (9, [2, 3]), (6, [2]), (8, [1, 3]), (7, [0, 4]), (1, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 3), ([0, 2], 6), ([0, 3], 7), ([0, 4], 1), ([1, 3], 3), ([1, 4], 1), ([2, 3], 6), ([3, 4], 1), ([0, 1, 3], 10), ([0, 1, 4], 4), ([0, 2, 3], 13), ([0, 2, 4], 7), ([0, 3, 4], 8), ([1, 2, 3], 9), ([1, 3, 4], 4), ([0, 1, 2, 3], 14), ([0, 1, 3, 4], 10), ([0, 2, 3, 4], 13), ([0, 1, 2, 3, 4], 15)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    15 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 15 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 0 (ask 1 (ask 6 (guess 3) (guess 4)) (guess 1)) (ask 3 (guess 0) (guess 2))) start = some 15 :=
  by decide +kernel
def bank : List Tree := [
  (ask 6 (ask 1 (ask 3 (ask 5 (guess 3) (guess 0)) (guess 2)) (guess 1)) (guess 4)),
  (ask 1 (ask 3 (ask 5 (guess 3) (ask 6 (guess 0) (guess 4))) (guess 2)) (guess 1)),
  (ask 5 (ask 1 (ask 3 (guess 3) (guess 2)) (guess 1)) (ask 6 (guess 0) (guess 4))),
  (ask 0 (ask 1 (ask 6 (guess 3) (guess 4)) (guess 1)) (ask 3 (guess 0) (guess 2)))]
def indices : List (List Nat) := [[0, 1, 1, 1, 1, 0], [1, 1, 0, 1, 1, 0], [1, 0, 0, 1, 1, 0], [1, 0, 0, 1, 1, 0]]
def prices : List (List Nat) := [[17, 17, 17, 17, 17, 17], [17, 17, 17, 17, 17, 17], [17, 17, 17, 17, 17, 17], [17, 17, 17, 17, 17, 17]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end imaging_a_shuffle

namespace imaging_b_plain
def m : Menu := [(6, [0, 1]), (3, [1, 2]), (5, [2, 3]), (9, [3, 4]), (9, [0]), (2, [2]), (9, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 3), ([0, 3], 5), ([0, 4], 6), ([1, 2], 2), ([1, 3], 3), ([1, 4], 3), ([2, 3], 2), ([3, 4], 5), ([0, 1, 2], 5), ([0, 1, 3], 8), ([0, 1, 4], 9), ([0, 3, 4], 11), ([1, 2, 3], 5), ([1, 3, 4], 8), ([2, 3, 4], 7), ([0, 1, 2, 3], 8), ([0, 1, 3, 4], 11), ([1, 2, 3, 4], 8), ([0, 1, 2, 3, 4], 13)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    13 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 13 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 0 (ask 2 (guess 4) (ask 5 (guess 3) (guess 2))) (ask 1 (guess 0) (guess 1))) start = some 13 :=
  by decide +kernel
def bank : List Tree := [
  (ask 5 (ask 1 (ask 2 (ask 0 (guess 4) (guess 0)) (guess 3)) (guess 1)) (guess 2)),
  (ask 5 (ask 2 (ask 0 (guess 4) (ask 1 (guess 0) (guess 1))) (guess 3)) (guess 2)),
  (ask 5 (ask 1 (ask 0 (ask 2 (guess 4) (guess 3)) (guess 0)) (guess 1)) (guess 2)),
  (ask 2 (ask 0 (guess 4) (ask 1 (guess 0) (guess 1))) (ask 5 (guess 3) (guess 2))),
  (ask 1 (ask 2 (ask 0 (guess 4) (guess 0)) (guess 3)) (ask 5 (guess 1) (guess 2))),
  (ask 0 (ask 2 (guess 4) (ask 5 (guess 3) (guess 2))) (ask 1 (guess 0) (guess 1)))]
def indices : List (List Nat) := [[0, 1, 2, 2, 3, 4], [1, 1, 0, 2, 1, 0], [2, 0, 0, 2, 1, 0], [2, 0, 0, 2, 1, 0]]
def prices : List (List Nat) := [[16, 16, 16, 16, 14, 14], [16, 16, 16, 16, 16, 16], [16, 16, 16, 16, 16, 16], [16, 16, 16, 16, 16, 16]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end imaging_b_plain

namespace imaging_b_shuffle
def m : Menu := [(3, [0, 2]), (9, [1]), (5, [2, 3]), (2, [2]), (9, [1, 3]), (6, [0, 4]), (9, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 3), ([0, 2], 2), ([0, 3], 3), ([0, 4], 3), ([1, 3], 5), ([1, 4], 6), ([2, 3], 2), ([3, 4], 5), ([0, 1, 3], 8), ([0, 1, 4], 9), ([0, 2, 3], 5), ([0, 2, 4], 5), ([0, 3, 4], 8), ([1, 2, 3], 7), ([1, 3, 4], 11), ([0, 1, 2, 3], 8), ([0, 1, 3, 4], 11), ([0, 2, 3, 4], 8), ([0, 1, 2, 3, 4], 13)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    13 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 13 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 3 (ask 5 (ask 2 (guess 1) (guess 3)) (ask 0 (guess 4) (guess 0))) (guess 2)) start = some 13 :=
  by decide +kernel
def bank : List Tree := [
  (ask 3 (ask 0 (ask 2 (ask 5 (guess 1) (guess 4)) (guess 3)) (guess 0)) (guess 2)),
  (ask 3 (ask 2 (ask 5 (guess 1) (ask 0 (guess 4) (guess 0))) (guess 3)) (guess 2)),
  (ask 2 (ask 5 (guess 1) (ask 0 (guess 4) (guess 0))) (ask 3 (guess 3) (guess 2))),
  (ask 0 (ask 2 (ask 5 (guess 1) (guess 4)) (guess 3)) (ask 3 (guess 0) (guess 2))),
  (ask 3 (ask 5 (ask 2 (guess 1) (guess 3)) (ask 0 (guess 4) (guess 0))) (guess 2))]
def indices : List (List Nat) := [[0, 1, 0, 0, 2, 3], [1, 1, 0, 0, 1, 0], [0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 1, 0]]
def prices : List (List Nat) := [[16, 16, 16, 16, 14, 14], [16, 16, 16, 16, 16, 16], [16, 16, 16, 16, 16, 16], [16, 16, 16, 16, 16, 16]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end imaging_b_shuffle

namespace replay_a_plain
def m : Menu := [(3, [0, 1]), (7, [1, 2]), (3, [0, 2]), (8, [0, 3]), (7, [1, 4]), (5, [3]), (7, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 3), ([0, 2], 3), ([0, 3], 3), ([0, 4], 3), ([1, 2], 3), ([1, 3], 3), ([1, 4], 3), ([2, 3], 3), ([2, 4], 3), ([3, 4], 5), ([0, 1, 2], 6), ([0, 2, 3], 6), ([0, 3, 4], 8), ([1, 2, 4], 6), ([1, 3, 4], 8), ([2, 3, 4], 8), ([0, 1, 2, 3], 6), ([0, 1, 2, 4], 6), ([0, 1, 2, 3, 4], 11)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    11 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 11 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 0 (ask 2 (ask 5 (guess 4) (guess 3)) (guess 2)) (ask 2 (guess 1) (guess 0))) start = some 11 :=
  by decide +kernel
def bank : List Tree := [
  (ask 0 (ask 2 (ask 5 (guess 4) (guess 3)) (guess 2)) (ask 2 (guess 1) (guess 0))),
  (ask 0 (ask 5 (ask 2 (guess 4) (guess 2)) (guess 3)) (ask 2 (guess 1) (guess 0)))]
def indices : List (List Nat) := [[1, 1, 0, 0, 1, 0], [0, 1, 0, 0, 1, 0], [0, 1, 0, 0, 1, 0], [0, 1, 0, 0, 1, 0]]
def prices : List (List Nat) := [[11, 11, 11, 11, 11, 11], [11, 11, 11, 11, 11, 11], [11, 11, 11, 11, 11, 11], [11, 11, 11, 11, 11, 11]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end replay_a_plain

namespace replay_a_shuffle
def m : Menu := [(7, [2, 3]), (7, [3, 4]), (8, [0, 1]), (3, [1, 3]), (3, [1, 4]), (7, [2]), (5, [0])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 3), ([0, 2], 5), ([0, 3], 3), ([0, 4], 3), ([1, 2], 3), ([1, 3], 3), ([1, 4], 3), ([2, 3], 3), ([2, 4], 3), ([3, 4], 3), ([0, 1, 2], 8), ([0, 1, 4], 6), ([0, 2, 3], 8), ([0, 2, 4], 8), ([1, 3, 4], 6), ([2, 3, 4], 6), ([0, 1, 3, 4], 6), ([1, 2, 3, 4], 6), ([0, 1, 2, 3, 4], 11)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    11 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 11 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 3 (ask 4 (ask 6 (guess 2) (guess 0)) (guess 4)) (ask 4 (guess 3) (guess 1))) start = some 11 :=
  by decide +kernel
def bank : List Tree := [
  (ask 3 (ask 4 (ask 6 (guess 2) (guess 0)) (guess 4)) (ask 4 (guess 3) (guess 1))),
  (ask 3 (ask 6 (ask 4 (guess 2) (guess 4)) (guess 0)) (ask 4 (guess 3) (guess 1)))]
def indices : List (List Nat) := [[1, 1, 0, 0, 1, 0], [0, 1, 0, 0, 1, 0], [0, 1, 0, 0, 1, 0], [0, 1, 0, 0, 1, 0]]
def prices : List (List Nat) := [[11, 11, 11, 11, 11, 11], [11, 11, 11, 11, 11, 11], [11, 11, 11, 11, 11, 11], [11, 11, 11, 11, 11, 11]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end replay_a_shuffle

namespace replay_b_plain
def m : Menu := [(9, [0, 1]), (6, [1, 2]), (9, [0, 2]), (1, [0, 3]), (9, [1, 4]), (9, [3]), (4, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 1), ([0, 2], 1), ([0, 3], 9), ([0, 4], 1), ([1, 2], 9), ([1, 3], 1), ([1, 4], 4), ([2, 3], 1), ([2, 4], 4), ([3, 4], 1), ([0, 1, 2], 10), ([0, 2, 3], 10), ([0, 3, 4], 10), ([1, 2, 4], 13), ([1, 3, 4], 5), ([2, 3, 4], 5), ([0, 1, 2, 3], 10), ([0, 1, 2, 4], 13), ([0, 1, 2, 3, 4], 14)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    14 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 14 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 0 (ask 3 (ask 6 (guess 2) (guess 4)) (guess 3)) (ask 3 (guess 1) (guess 0))) start = some 14 :=
  by decide +kernel
def bank : List Tree := [
  (ask 3 (ask 6 (ask 0 (guess 2) (guess 1)) (guess 4)) (ask 0 (guess 3) (guess 0))),
  (ask 6 (ask 0 (ask 3 (guess 2) (guess 3)) (ask 3 (guess 1) (guess 0))) (guess 4)),
  (ask 0 (ask 3 (ask 6 (guess 2) (guess 4)) (guess 3)) (ask 3 (guess 1) (guess 0)))]
def indices : List (List Nat) := [[1, 1, 0, 1, 1, 1], [1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1]]
def prices : List (List Nat) := [[14, 14, 14, 14, 14, 14], [14, 14, 14, 14, 14, 14], [14, 14, 14, 14, 14, 14], [14, 14, 14, 14, 14, 14]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end replay_b_plain

namespace replay_b_shuffle
def m : Menu := [(9, [2, 3]), (6, [3, 4]), (1, [0, 1]), (9, [1, 3]), (9, [1, 4]), (4, [2]), (9, [0])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 9), ([0, 2], 1), ([0, 3], 1), ([0, 4], 1), ([1, 2], 1), ([1, 3], 1), ([1, 4], 1), ([2, 3], 4), ([2, 4], 4), ([3, 4], 9), ([0, 1, 2], 10), ([0, 1, 4], 10), ([0, 2, 3], 5), ([0, 2, 4], 5), ([1, 3, 4], 10), ([2, 3, 4], 13), ([0, 1, 3, 4], 10), ([1, 2, 3, 4], 13), ([0, 1, 2, 3, 4], 14)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    14 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 14 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 2 (ask 0 (guess 4) (ask 5 (guess 3) (guess 2))) (ask 3 (guess 0) (guess 1))) start = some 14 :=
  by decide +kernel
def bank : List Tree := [
  (ask 2 (ask 5 (ask 0 (guess 4) (guess 3)) (guess 2)) (ask 3 (guess 0) (guess 1))),
  (ask 5 (ask 0 (ask 3 (ask 2 (guess 4) (guess 0)) (guess 1)) (guess 3)) (guess 2)),
  (ask 5 (ask 2 (ask 0 (guess 4) (guess 3)) (ask 3 (guess 0) (guess 1))) (guess 2)),
  (ask 5 (ask 3 (ask 2 (guess 4) (guess 0)) (ask 2 (guess 3) (guess 1))) (guess 2)),
  (ask 2 (ask 0 (guess 4) (ask 5 (guess 3) (guess 2))) (ask 3 (guess 0) (guess 1)))]
def indices : List (List Nat) := [[3, 3, 0, 2, 1, 2], [2, 1, 2, 2, 1, 2], [2, 1, 2, 2, 1, 2], [2, 1, 2, 2, 1, 2]]
def prices : List (List Nat) := [[14, 14, 14, 14, 23, 14], [14, 23, 14, 14, 23, 14], [14, 23, 14, 14, 23, 14], [14, 23, 14, 14, 23, 14]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end replay_b_shuffle

namespace settlement_a_plain
def m : Menu := [(6, [0, 1]), (2, [1, 2]), (6, [2, 3]), (4, [0, 3]), (3, [0, 4]), (9, [2]), (3, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 2), ([0, 3], 3), ([0, 4], 3), ([1, 2], 6), ([1, 3], 2), ([1, 4], 2), ([2, 3], 2), ([2, 4], 2), ([3, 4], 3), ([0, 1, 3], 5), ([0, 1, 4], 5), ([0, 3, 4], 6), ([1, 2, 3], 8), ([1, 2, 4], 8), ([2, 3, 4], 5), ([0, 1, 2, 3], 8), ([0, 1, 3, 4], 6), ([0, 1, 2, 3, 4], 8)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    8 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 8 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 1 (ask 4 (guess 3) (ask 6 (guess 0) (guess 4))) (ask 0 (guess 2) (guess 1))) start = some 8 :=
  by decide +kernel
def bank : List Tree := [
  (ask 1 (ask 4 (guess 3) (ask 6 (guess 0) (guess 4))) (ask 0 (guess 2) (guess 1))),
  (ask 6 (ask 4 (ask 0 (ask 1 (guess 3) (guess 2)) (guess 1)) (guess 0)) (guess 4)),
  (ask 4 (ask 0 (ask 1 (guess 3) (guess 2)) (guess 1)) (ask 6 (guess 0) (guess 4)))]
def indices : List (List Nat) := [[1, 2, 0, 2, 1, 1], [1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1]]
def prices : List (List Nat) := [[14, 11, 8, 11, 14, 14], [14, 14, 14, 14, 14, 14], [14, 14, 14, 14, 14, 14], [14, 14, 14, 14, 14, 14]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end settlement_a_plain

namespace settlement_a_shuffle
def m : Menu := [(3, [0, 2]), (6, [1, 4]), (4, [1, 2]), (9, [4]), (6, [2, 3]), (3, [0]), (2, [3, 4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 3), ([0, 2], 3), ([0, 3], 2), ([0, 4], 2), ([1, 2], 3), ([1, 3], 2), ([1, 4], 2), ([2, 3], 2), ([3, 4], 6), ([0, 1, 2], 6), ([0, 1, 4], 5), ([0, 2, 3], 5), ([0, 3, 4], 8), ([1, 2, 3], 5), ([1, 3, 4], 8), ([0, 1, 2, 3], 6), ([1, 2, 3, 4], 8), ([0, 1, 2, 3, 4], 8)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    8 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 8 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 6 (ask 0 (guess 1) (ask 5 (guess 2) (guess 0))) (ask 1 (guess 3) (guess 4))) start = some 8 :=
  by decide +kernel
def bank : List Tree := [
  (ask 6 (ask 0 (guess 1) (ask 5 (guess 2) (guess 0))) (ask 1 (guess 3) (guess 4))),
  (ask 5 (ask 0 (ask 1 (guess 3) (ask 6 (guess 1) (guess 4))) (guess 2)) (guess 0)),
  (ask 0 (ask 1 (guess 3) (ask 6 (guess 1) (guess 4))) (ask 5 (guess 2) (guess 0)))]
def indices : List (List Nat) := [[1, 2, 0, 2, 1, 1], [1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1]]
def prices : List (List Nat) := [[14, 11, 8, 11, 14, 14], [14, 14, 14, 14, 14, 14], [14, 14, 14, 14, 14, 14], [14, 14, 14, 14, 14, 14]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end settlement_a_shuffle

namespace settlement_b_plain
def m : Menu := [(1, [0, 1]), (7, [1, 2]), (9, [2, 3]), (4, [0, 3]), (2, [0, 4]), (2, [2]), (7, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 2), ([0, 3], 1), ([0, 4], 1), ([1, 2], 1), ([1, 3], 1), ([1, 4], 1), ([2, 3], 2), ([2, 4], 2), ([3, 4], 2), ([0, 1, 3], 3), ([0, 1, 4], 3), ([0, 3, 4], 3), ([1, 2, 3], 3), ([1, 2, 4], 3), ([2, 3, 4], 4), ([0, 1, 2, 3], 3), ([0, 1, 3, 4], 3), ([0, 1, 2, 3, 4], 5)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    5 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 5 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 0 (ask 4 (ask 5 (guess 3) (guess 2)) (guess 4)) (ask 4 (guess 1) (guess 0))) start = some 5 :=
  by decide +kernel
def bank : List Tree := [
  (ask 0 (ask 4 (ask 5 (guess 3) (guess 2)) (guess 4)) (ask 4 (guess 1) (guess 0))),
  (ask 4 (ask 5 (ask 0 (guess 3) (guess 1)) (guess 2)) (ask 0 (guess 4) (guess 0)))]
def indices : List (List Nat) := [[1, 1, 0, 0, 1, 0], [0, 1, 0, 0, 1, 0], [0, 1, 0, 0, 1, 0], [0, 1, 0, 0, 1, 0]]
def prices : List (List Nat) := [[5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end settlement_b_plain

namespace settlement_b_shuffle
def m : Menu := [(2, [0, 2]), (9, [1, 4]), (4, [1, 2]), (2, [4]), (1, [2, 3]), (7, [0]), (7, [3, 4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 2), ([0, 2], 1), ([0, 3], 1), ([0, 4], 2), ([1, 2], 1), ([1, 3], 1), ([1, 4], 2), ([2, 3], 2), ([3, 4], 1), ([0, 1, 2], 3), ([0, 1, 4], 4), ([0, 2, 3], 3), ([0, 3, 4], 3), ([1, 2, 3], 3), ([1, 3, 4], 3), ([0, 1, 2, 3], 3), ([1, 2, 3, 4], 3), ([0, 1, 2, 3, 4], 5)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    5 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 5 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 0 (ask 3 (ask 4 (guess 1) (guess 3)) (guess 4)) (ask 4 (guess 0) (guess 2))) start = some 5 :=
  by decide +kernel
def bank : List Tree := [
  (ask 4 (ask 0 (ask 3 (guess 1) (guess 4)) (guess 0)) (ask 0 (guess 3) (guess 2))),
  (ask 0 (ask 3 (ask 4 (guess 1) (guess 3)) (guess 4)) (ask 4 (guess 0) (guess 2)))]
def indices : List (List Nat) := [[1, 1, 0, 1, 1, 1], [1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1]]
def prices : List (List Nat) := [[5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end settlement_b_shuffle

namespace hoist_a_plain
def m : Menu := [(3, [0, 1]), (7, [1, 2]), (3, [2, 3]), (8, [3, 4]), (8, [0, 4]), (8, [0, 2]), (9, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 7), ([0, 2], 3), ([0, 3], 3), ([0, 4], 3), ([1, 2], 3), ([1, 3], 3), ([1, 4], 3), ([2, 3], 7), ([3, 4], 3), ([0, 1, 2], 10), ([0, 1, 4], 10), ([0, 3, 4], 6), ([1, 2, 3], 10), ([1, 3, 4], 6), ([2, 3, 4], 10), ([0, 1, 2, 3], 10), ([0, 1, 2, 3, 4], 13)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    13 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 13 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 0 (ask 1 (ask 2 (guess 4) (guess 3)) (guess 2)) (ask 1 (guess 0) (guess 1))) start = some 13 :=
  by decide +kernel
def bank : List Tree := [
  (ask 0 (ask 2 (guess 4) (ask 1 (guess 3) (guess 2))) (ask 1 (guess 0) (guess 1))),
  (ask 1 (ask 0 (ask 2 (guess 4) (guess 3)) (guess 0)) (ask 0 (guess 2) (guess 1))),
  (ask 0 (ask 1 (ask 2 (guess 4) (guess 3)) (guess 2)) (ask 1 (guess 0) (guess 1)))]
def indices : List (List Nat) := [[1, 1, 0, 2, 1, 0], [2, 1, 2, 2, 1, 2], [2, 0, 2, 2, 0, 2], [2, 0, 2, 2, 0, 2]]
def prices : List (List Nat) := [[13, 13, 13, 13, 13, 13], [13, 13, 13, 13, 13, 13], [13, 13, 13, 13, 13, 13], [13, 13, 13, 13, 13, 13]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end hoist_a_plain

namespace hoist_a_shuffle
def m : Menu := [(3, [0, 3]), (8, [1, 4]), (9, [1]), (8, [3, 4]), (7, [2, 3]), (3, [2, 4]), (8, [0, 1])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 3), ([0, 2], 3), ([0, 3], 7), ([0, 4], 3), ([1, 2], 3), ([1, 4], 3), ([2, 3], 3), ([2, 4], 7), ([3, 4], 3), ([0, 1, 2], 6), ([0, 1, 3], 10), ([0, 1, 4], 6), ([0, 2, 3], 10), ([1, 2, 4], 10), ([2, 3, 4], 10), ([0, 2, 3, 4], 10), ([0, 1, 2, 3, 4], 13)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    13 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 13 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 0 (ask 4 (ask 5 (guess 1) (guess 4)) (guess 2)) (ask 4 (guess 0) (guess 3))) start = some 13 :=
  by decide +kernel
def bank : List Tree := [
  (ask 0 (ask 5 (guess 1) (ask 4 (guess 4) (guess 2))) (ask 4 (guess 0) (guess 3))),
  (ask 4 (ask 0 (ask 5 (guess 1) (guess 4)) (guess 0)) (ask 0 (guess 2) (guess 3))),
  (ask 0 (ask 4 (ask 5 (guess 1) (guess 4)) (guess 2)) (ask 4 (guess 0) (guess 3)))]
def indices : List (List Nat) := [[1, 1, 0, 2, 1, 0], [2, 1, 2, 2, 1, 2], [2, 0, 2, 2, 0, 2], [2, 0, 2, 2, 0, 2]]
def prices : List (List Nat) := [[13, 13, 13, 13, 13, 13], [13, 13, 13, 13, 13, 13], [13, 13, 13, 13, 13, 13], [13, 13, 13, 13, 13, 13]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end hoist_a_shuffle

namespace hoist_b_plain
def m : Menu := [(4, [0, 1]), (8, [1, 2]), (2, [2, 3]), (9, [3, 4]), (1, [0, 4]), (8, [0, 2]), (2, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 1), ([0, 2], 1), ([0, 3], 1), ([0, 4], 2), ([1, 2], 2), ([1, 3], 2), ([1, 4], 1), ([2, 3], 8), ([3, 4], 1), ([0, 1, 2], 3), ([0, 1, 4], 3), ([0, 3, 4], 3), ([1, 2, 3], 10), ([1, 3, 4], 3), ([2, 3, 4], 9), ([0, 1, 2, 3], 10), ([0, 1, 2, 3, 4], 10)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    10 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 10 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 2 (ask 4 (guess 1) (ask 6 (guess 0) (guess 4))) (ask 1 (guess 3) (guess 2))) start = some 10 :=
  by decide +kernel
def bank : List Tree := [
  (ask 4 (ask 2 (guess 1) (ask 1 (guess 3) (guess 2))) (ask 6 (guess 0) (guess 4))),
  (ask 6 (ask 4 (ask 1 (guess 3) (ask 2 (guess 1) (guess 2))) (guess 0)) (guess 4)),
  (ask 4 (ask 1 (guess 3) (ask 2 (guess 1) (guess 2))) (ask 6 (guess 0) (guess 4))),
  (ask 2 (ask 4 (guess 1) (ask 6 (guess 0) (guess 4))) (ask 1 (guess 3) (guess 2)))]
def indices : List (List Nat) := [[2, 2, 0, 2, 2, 0], [2, 1, 2, 2, 1, 2], [2, 0, 2, 2, 0, 2], [2, 0, 2, 2, 0, 2]]
def prices : List (List Nat) := [[11, 11, 11, 11, 11, 11], [11, 13, 11, 11, 13, 11], [11, 11, 11, 11, 11, 11], [11, 11, 11, 11, 11, 11]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end hoist_b_plain

namespace hoist_b_shuffle
def m : Menu := [(2, [0, 3]), (1, [1, 4]), (2, [1]), (8, [3, 4]), (8, [2, 3]), (4, [2, 4]), (9, [0, 1])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 1), ([0, 2], 2), ([0, 3], 8), ([0, 4], 1), ([1, 2], 1), ([1, 4], 2), ([2, 3], 2), ([2, 4], 1), ([3, 4], 1), ([0, 1, 2], 3), ([0, 1, 3], 9), ([0, 1, 4], 3), ([0, 2, 3], 10), ([1, 2, 4], 3), ([2, 3, 4], 3), ([0, 2, 3, 4], 10), ([0, 1, 2, 3, 4], 10)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    10 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 10 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 0 (ask 1 (guess 2) (ask 2 (guess 4) (guess 1))) (ask 3 (guess 0) (guess 3))) start = some 10 :=
  by decide +kernel
def bank : List Tree := [
  (ask 1 (ask 0 (guess 2) (ask 3 (guess 0) (guess 3))) (ask 2 (guess 4) (guess 1))),
  (ask 2 (ask 1 (ask 3 (ask 0 (guess 2) (guess 0)) (guess 3)) (guess 4)) (guess 1)),
  (ask 1 (ask 3 (ask 0 (guess 2) (guess 0)) (guess 3)) (ask 2 (guess 4) (guess 1))),
  (ask 0 (ask 1 (guess 2) (ask 2 (guess 4) (guess 1))) (ask 3 (guess 0) (guess 3)))]
def indices : List (List Nat) := [[2, 2, 0, 0, 2, 0], [0, 1, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]]
def prices : List (List Nat) := [[11, 11, 11, 11, 11, 11], [11, 13, 11, 11, 13, 11], [11, 11, 11, 11, 11, 11], [11, 11, 11, 11, 11, 11]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end hoist_b_shuffle

namespace site_a_plain
def m : Menu := [(5, [0, 1]), (3, [1, 2]), (9, [2, 3]), (5, [0, 3]), (1, [0, 4]), (1, [2, 4]), (7, [1])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 1), ([0, 3], 1), ([0, 4], 1), ([1, 2], 1), ([1, 3], 3), ([1, 4], 1), ([2, 3], 1), ([2, 4], 1), ([3, 4], 1), ([0, 1, 3], 4), ([0, 1, 4], 2), ([0, 3, 4], 2), ([1, 2, 3], 4), ([1, 2, 4], 2), ([2, 3, 4], 2), ([0, 2, 3, 4], 2), ([0, 1, 2, 3, 4], 5)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    5 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 5 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 1 (ask 4 (guess 3) (ask 5 (guess 0) (guess 4))) (ask 5 (guess 1) (guess 2))) start = some 5 :=
  by decide +kernel
def bank : List Tree := [
  (ask 4 (ask 5 (ask 1 (guess 3) (guess 1)) (guess 2)) (ask 5 (guess 0) (guess 4))),
  (ask 4 (ask 1 (guess 3) (ask 5 (guess 1) (guess 2))) (ask 5 (guess 0) (guess 4))),
  (ask 1 (ask 4 (guess 3) (ask 5 (guess 0) (guess 4))) (ask 5 (guess 1) (guess 2)))]
def indices : List (List Nat) := [[1, 1, 0, 1, 1, 0], [1, 1, 1, 1, 1, 1], [1, 0, 1, 1, 0, 1], [1, 0, 1, 1, 0, 1]]
def prices : List (List Nat) := [[5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end site_a_plain

namespace site_a_shuffle
def m : Menu := [(1, [0, 3]), (9, [1, 2]), (5, [3, 4]), (5, [1, 3]), (1, [0, 2]), (3, [2, 4]), (7, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 1), ([0, 2], 1), ([0, 3], 1), ([0, 4], 1), ([1, 2], 1), ([1, 3], 1), ([1, 4], 3), ([2, 4], 1), ([3, 4], 1), ([0, 1, 2], 2), ([0, 1, 3], 2), ([0, 2, 4], 2), ([0, 3, 4], 2), ([1, 2, 4], 4), ([1, 3, 4], 4), ([0, 1, 2, 3], 2), ([0, 1, 2, 3, 4], 5)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    5 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 5 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 0 (ask 4 (ask 5 (guess 1) (guess 4)) (guess 2)) (ask 4 (guess 3) (guess 0))) start = some 5 :=
  by decide +kernel
def bank : List Tree := [
  (ask 0 (ask 4 (ask 5 (guess 1) (guess 4)) (guess 2)) (ask 4 (guess 3) (guess 0))),
  (ask 0 (ask 5 (guess 1) (ask 4 (guess 4) (guess 2))) (ask 4 (guess 3) (guess 0)))]
def indices : List (List Nat) := [[1, 1, 0, 0, 1, 0], [0, 1, 0, 0, 1, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]]
def prices : List (List Nat) := [[5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5], [5, 5, 5, 5, 5, 5]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end site_a_shuffle

namespace site_b_plain
def m : Menu := [(2, [0, 1]), (6, [1, 2]), (5, [2, 3]), (2, [0, 3]), (7, [0, 4]), (3, [2, 4]), (4, [1])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 2), ([0, 3], 2), ([0, 4], 2), ([1, 2], 2), ([1, 3], 2), ([1, 4], 2), ([2, 3], 2), ([2, 4], 5), ([3, 4], 2), ([0, 1, 3], 4), ([0, 1, 4], 4), ([0, 3, 4], 4), ([1, 2, 3], 4), ([1, 2, 4], 7), ([2, 3, 4], 7), ([0, 2, 3, 4], 7), ([0, 1, 2, 3, 4], 8)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    8 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 8 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 5 (ask 0 (guess 3) (ask 3 (guess 1) (guess 0))) (ask 2 (guess 4) (guess 2))) start = some 8 :=
  by decide +kernel
def bank : List Tree := [
  (ask 0 (ask 3 (ask 2 (guess 4) (guess 2)) (guess 3)) (ask 3 (guess 1) (guess 0))),
  (ask 0 (ask 2 (guess 4) (ask 3 (guess 2) (guess 3))) (ask 3 (guess 1) (guess 0))),
  (ask 5 (ask 0 (guess 3) (ask 3 (guess 1) (guess 0))) (ask 2 (guess 4) (guess 2)))]
def indices : List (List Nat) := [[1, 1, 0, 1, 1, 0], [1, 1, 1, 1, 1, 1], [1, 0, 1, 1, 0, 1], [1, 0, 1, 1, 0, 1]]
def prices : List (List Nat) := [[9, 9, 9, 9, 9, 9], [9, 9, 9, 9, 9, 9], [9, 9, 9, 9, 9, 9], [9, 9, 9, 9, 9, 9]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end site_b_plain

namespace site_b_shuffle
def m : Menu := [(7, [0, 3]), (5, [1, 2]), (2, [3, 4]), (2, [1, 3]), (3, [0, 2]), (6, [2, 4]), (4, [4])]
def table : List (State × Nat) := [([], 0), ([0], 0), ([1], 0), ([2], 0), ([3], 0), ([4], 0), ([0, 1], 2), ([0, 2], 5), ([0, 3], 2), ([0, 4], 2), ([1, 2], 2), ([1, 3], 2), ([1, 4], 2), ([2, 4], 2), ([3, 4], 2), ([0, 1, 2], 7), ([0, 1, 3], 4), ([0, 2, 4], 7), ([0, 3, 4], 4), ([1, 2, 4], 4), ([1, 3, 4], 4), ([0, 1, 2, 3], 7), ([0, 1, 2, 3, 4], 8)]
def start : State := [0,1,2,3,4]
theorem checked : valid m (table.map Prod.fst) (value table) = true :=
  by decide +kernel
theorem minimum (t : Tree) (n : Nat) (h : cost m t start = some n) :
    8 ≤ n := by
  have bound := lower checked t (by decide +kernel : start ∈ table.map Prod.fst) h
  rw [show value table start = 8 by decide +kernel] at bound
  exact bound
theorem attained : cost m (ask 4 (ask 2 (guess 1) (ask 3 (guess 4) (guess 3))) (ask 1 (guess 0) (guess 2))) start = some 8 :=
  by decide +kernel
def bank : List Tree := [
  (ask 2 (ask 3 (ask 1 (guess 0) (guess 2)) (guess 1)) (ask 3 (guess 4) (guess 3))),
  (ask 2 (ask 1 (guess 0) (ask 3 (guess 2) (guess 1))) (ask 3 (guess 4) (guess 3))),
  (ask 4 (ask 2 (guess 1) (ask 3 (guess 4) (guess 3))) (ask 1 (guess 0) (guess 2)))]
def indices : List (List Nat) := [[1, 1, 0, 1, 1, 0], [1, 1, 1, 1, 1, 1], [1, 0, 1, 1, 0, 1], [1, 0, 1, 1, 0, 1]]
def prices : List (List Nat) := [[9, 9, 9, 9, 9, 9], [9, 9, 9, 9, 9, 9], [9, 9, 9, 9, 9, 9], [9, 9, 9, 9, 9, 9]]
theorem exactCosts : replay m bank indices = prices.map (List.map some) :=
  by decide +kernel
end site_b_shuffle

def totals (cases : List (List (List Nat))) : List Nat :=
  [0,1,2,3].map fun i => (cases.map fun rows => (rows[i]?.getD []).sum).sum
theorem sum_allCases : totals [ward_a_plain.prices, ward_a_shuffle.prices, ward_b_plain.prices, ward_b_shuffle.prices, imaging_a_plain.prices, imaging_a_shuffle.prices, imaging_b_plain.prices, imaging_b_shuffle.prices, replay_a_plain.prices, replay_a_shuffle.prices, replay_b_plain.prices, replay_b_shuffle.prices, settlement_a_plain.prices, settlement_a_shuffle.prices, settlement_b_plain.prices, settlement_b_shuffle.prices, hoist_a_plain.prices, hoist_a_shuffle.prices, hoist_b_plain.prices, hoist_b_shuffle.prices, site_a_plain.prices, site_a_shuffle.prices, site_b_plain.prices, site_b_shuffle.prices] =
    [1667, 1730, 1722, 1722] := by decide +kernel
theorem sum_healthcare : totals [ward_a_plain.prices, ward_a_shuffle.prices, ward_b_plain.prices, ward_b_shuffle.prices, imaging_a_plain.prices, imaging_a_shuffle.prices, imaging_b_plain.prices, imaging_b_shuffle.prices] =
    [698, 720, 720, 720] := by decide +kernel
theorem sum_trading : totals [replay_a_plain.prices, replay_a_shuffle.prices, replay_b_plain.prices, replay_b_shuffle.prices, settlement_a_plain.prices, settlement_a_shuffle.prices, settlement_b_plain.prices, settlement_b_shuffle.prices] =
    [513, 546, 546, 546] := by decide +kernel
theorem sum_construction : totals [hoist_a_plain.prices, hoist_a_shuffle.prices, hoist_b_plain.prices, hoist_b_shuffle.prices, site_a_plain.prices, site_a_shuffle.prices, site_b_plain.prices, site_b_shuffle.prices] =
    [456, 464, 456, 456] := by decide +kernel
theorem sum_plain : totals [ward_a_plain.prices, ward_b_plain.prices, imaging_a_plain.prices, imaging_b_plain.prices, replay_a_plain.prices, replay_b_plain.prices, settlement_a_plain.prices, settlement_b_plain.prices, hoist_a_plain.prices, hoist_b_plain.prices, site_a_plain.prices, site_b_plain.prices] =
    [829, 856, 852, 852] := by decide +kernel
theorem sum_shuffle : totals [ward_a_shuffle.prices, ward_b_shuffle.prices, imaging_a_shuffle.prices, imaging_b_shuffle.prices, replay_a_shuffle.prices, replay_b_shuffle.prices, settlement_a_shuffle.prices, settlement_b_shuffle.prices, hoist_a_shuffle.prices, hoist_b_shuffle.prices, site_a_shuffle.prices, site_b_shuffle.prices] =
    [838, 874, 870, 870] := by decide +kernel

end Disambiguation
