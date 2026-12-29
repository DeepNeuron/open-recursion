import Fairness

namespace Disambiguation
open Tree

-- A deterministic equivariant output must be fixed by every input symmetry.
theorem fixedOutput {X Y : Type} (f : X → Y) (g : X → X) (h : Y → Y)
    (equiv : ∀ x, f (g x) = h (f x)) (x : X) (auto : g x = x) :
    h (f x) = f x := by rw [← equiv, auto]

-- Coordinate systems are bijections. Equality of the canonical readings in
-- all tied systems is exactly invariance under the relative permutations.
theorem frameAgreement {ι : Type} (x : ι → Nat) (a b : ι → ι)
    (inverse : ι → ι) (left : ∀ i, inverse (a i) = i) (right : ∀ i, a (inverse i) = i) :
    (∀ i, x (a i) = x (b i)) ↔ ∀ j, x j = x (b (inverse j)) := by
  constructor
  · intro h j
    simpa only [right] using h (inverse j)
  · intro h i
    simpa only [left] using h (a i)

abbrev Pair := Nat × Nat
abbrev Bank := State → List Pair

-- Each node charges just the cases reaching it. Track cases 0 and 1.
def addPair (s : State) (fee : Nat) (x y : Pair) : Pair :=
  ((if 0 ∈ s then fee else 0) + x.1 + y.1,
   (if 1 ∈ s then fee else 0) + x.2 + y.2)

def pairCost (m : Menu) : Tree → State → Pair
  | guess _, _ => (0, 0)
  | ask a l r, s =>
    if s = [] then (0, 0) else
      let p := m[a]?.getD (0, [])
      addPair s p.1 (pairCost m l (branch s p false)) (pairCost m r (branch s p true))

def covers (m : Menu) (states : List State) (v : State → Nat) (bank : Bank) : Bool :=
  states.all fun s =>
    (s.length > 1 || (bank s).contains (0, 0)) &&
    m.all fun p =>
      let l := branch s p false
      let r := branch s p true
      if v s = s.length * p.1 + v l + v r then
        (bank l).all fun x => (bank r).all fun y =>
          (bank s).contains (addPair s p.1 x y)
      else true

-- Every total-minimal tree has a pair in the certified bank. The proof
-- allows repeated probes and non-informative steps.
theorem covered {m : Menu} {states : List State} {v : State → Nat} {bank : Bank}
    (ok : validSum m states v = true) (allPairs : covers m states v bank = true)
    (t : Tree) {s : State} (hs : s ∈ states) (hc : total m t s = some (v s)) :
    pairCost m t s ∈ bank s := by
  induction t generalizing s with
  | guess i =>
    have h := (Bool.and_eq_true_iff.mp (List.all_eq_true.mp allPairs s hs)).1
    simp only [total] at hc
    split at hc
    · rename_i eq
      rcases eq with rfl | rfl <;> simp at h <;> exact h
    · contradiction
  | ask a l r ihl ihr =>
    have entry := Bool.and_eq_true_iff.mp (List.all_eq_true.mp allPairs s hs)
    by_cases he : s = []
    · have h := entry.1
      subst s
      simp at h
      simpa [pairCost] using h
    cases hp : m[a]? with
    | none => simp [total, he, hp] at hc
    | some p =>
      have mem := List.mem_of_getElem? hp
      have step := List.all_eq_true.mp
        (Bool.and_eq_true_iff.mp (List.all_eq_true.mp ok s hs)).2 p mem
      simp only [Bool.and_eq_true, List.contains_iff_mem, decide_eq_true_eq] at step
      cases hl : total m l (branch s p false) with
      | none => simp [total, he, hp, hl] at hc
      | some x =>
        cases hr : total m r (branch s p true) with
        | none => simp [total, he, hp, hl, hr] at hc
        | some y =>
          simp [total, he, hp, hl, hr] at hc
          have lx := lowerSum ok l step.1.1 hl
          have ry := lowerSum ok r step.1.2 hr
          have tight : v s = s.length * p.1 + v (branch s p false) + v (branch s p true) := by omega
          have u := ihl step.1.1 (hl.trans (congrArg some (by omega)))
          have z := ihr step.1.2 (hr.trans (congrArg some (by omega)))
          have closure := List.all_eq_true.mp entry.2 p mem
          simp only [if_pos tight] at closure
          have hit := List.all_eq_true.mp (List.all_eq_true.mp closure _ u) _ z
          simpa [pairCost, he, hp] using hit

end Disambiguation

namespace Disambiguation

def flipTwin (i : Nat) := if i == 0 then 1 else if i == 1 then 0 else i

def preservesTwins (m : Menu) : Bool :=
  m.all fun p => m.any fun q =>
    p.1 == q.1 && start.all fun i => p.2.contains i == q.2.contains (flipTwin i)

def equalTwins (v : List Nat) := v[0]? == v[1]?

def correct (vectors : List (List Nat)) (mirror blocked : Bool) : List Nat → Bool
  | [] => blocked
  | [i] => !blocked && (vectors[i]?.any fun v => !mirror || equalTwins v)
  | _ => false

theorem obstruction {m : Menu} {states : List State} {v : State → Nat} {bank : Bank}
    (ok : validSum m states v = true) (allPairs : covers m states v bank = true)
    (hs : start ∈ states) (gap : (bank start).all (fun q => q.1 != q.2) = true)
    (t : Tree) (hc : total m t start = some (v start)) :
    (pairCost m t start).1 ≠ (pairCost m t start).2 := by
  have h := List.all_eq_true.mp gap _ (covered ok allPairs t hs hc)
  simpa using h

end Disambiguation
