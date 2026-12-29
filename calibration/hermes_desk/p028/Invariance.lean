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

def start : State := [0,1,2,3,4]

def firstBound (v : State → Nat) (p : Probe) : Nat :=
  p.1 + max (v (branch start p false)) (v (branch start p true))

def separated (m : Menu) (v : State → Nat) (winner best : Nat) : Bool :=
  (List.range m.length).all fun i =>
    i == winner || best < firstBound v (m[i]?.getD (0, []))

theorem forced {m : Menu} {states : List State} {v : State → Nat}
    {winner best : Nat} (ok : valid m states v = true) (hs : start ∈ states)
    (sep : separated m v winner best = true)
    (a : Nat) (l r : Tree) (hc : cost m (ask a l r) start = some best) :
    a = winner := by
  have h := (Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok start hs)).2
  have ne : start ≠ [] := by decide
  cases hp : m[a]? with
  | none => simp [cost, ne, hp] at hc
  | some p =>
    have step := List.all_eq_true.mp h p (List.mem_of_getElem? hp)
    simp only [Bool.and_eq_true, List.contains_iff_mem, decide_eq_true_eq] at step
    have ha := (List.getElem?_eq_some_iff.mp hp).choose
    have gap := List.all_eq_true.mp sep a (List.mem_range.mpr ha)
    simp [hp, firstBound] at gap
    cases hl : cost m l (branch start p false) with
    | none => simp [cost, ne, hp, hl] at hc
    | some x =>
      cases hr : cost m r (branch start p true) with
      | none => simp [cost, ne, hp, hl, hr] at hc
      | some y =>
        simp [cost, ne, hp, hl, hr] at hc
        have left := lower ok l step.1.1 hl
        have right := lower ok r step.1.2 hr
        omega

-- A row associates each informative physical index with its numeric rank.
-- Equal ranks retain ties. Priority can put any one rival before the pick.
abbrev Row := List (Nat × Nat)

def strict (a x : Nat) (row : Row) : Bool :=
  row.all fun q => q.1 == a || x < q.2

theorem everyPriority (a x : Nat) (row : Row) :
    strict a x row = true ↔
    ∀ order : Nat → Nat, ∀ q ∈ row,
      x < q.2 ∨ (x = q.2 ∧ order a ≤ order q.1) ∨ q.1 = a := by
  constructor
  · intro h order q hq
    have step := List.all_eq_true.mp h q hq
    simp at step
    omega
  · intro h
    apply List.all_eq_true.mpr
    intro q hq
    by_cases eq : q.1 = a
    · simp [eq]
    · have step := h (fun i => if i = a then 1 else 0) q hq
      simp [eq] at step
      simp [step]

-- Two identical useful probes are fixed as a menu by exchanging them.
-- An equivariant single-valued selector would have to equal its opposite.
theorem twins (choose : (Probe × Probe) → Bool) (p : Probe) :
    choose (p,p) ≠ !(choose (p,p)) := by
  cases choose (p,p) <;> decide

def nodes (m : Menu) : Tree → State → List (Nat × State)
  | guess _, _ => []
  | ask a l r, s => (a,s) :: (nodes m l (branch s (m[a]?.getD (0,[])) false) ++
                              nodes m r (branch s (m[a]?.getD (0,[])) true))

def active (m : Menu) (s : State) :=
  (List.range m.length).filter fun i =>
    let p := m[i]?.getD (0, [])
    !(branch s p true).isEmpty && !(branch s p false).isEmpty

def replay (m : Menu) (t : Tree) (rows : List Row) : Option (Nat × Bool) := do
  let n ← cost m t start
  let visits := nodes m t start
  guard (visits.length == rows.length)
  let results ← (visits.zip rows).mapM fun ((a, s), row) => do
    guard (row.map Prod.fst == active m s)
    let x ← row.lookup a
    guard (row.all fun q => x < q.2 || (x == q.2 && a ≤ q.1))
    return strict a x row
  return (n, results.all id)

end Disambiguation
