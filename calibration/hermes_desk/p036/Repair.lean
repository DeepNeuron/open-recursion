import Discovery

namespace Repair
open Discovery

abbrev Pair := World × World

-- Set bit i when the candidate emits the same bit on both sides of pair i.
def misses (pairs : List Pair) (layout : Layout) (p : Program) : Nat :=
  pairs.foldr (fun (a,b) m =>
    2*m + if report layout p a == report layout p b then 1 else 0) 0

def accepts (memory bad : Nat) : Bool := memory &&& bad == 0

def forces (badSets : List Nat) (memory : Nat) : Bool :=
  badSets.all fun bad => bad == 0 || !accepts memory bad

def weight (memory : Nat) := (List.range 7).countP fun i => memory.testBit i

-- A six-element obstruction to certificates of size five or less.
def obstruction : List Nat := [1,2,4,16,64,40]

theorem lower : ∀ m : Fin 128, forces obstruction m.val = true → 6 ≤ weight m.val := by
  decide +kernel

theorem necessary (catalog : List Nat) (contains : ∀ b ∈ obstruction, b ∈ catalog)
    (m : Fin 128) (h : forces catalog m.val = true) : 6 ≤ weight m.val := by
  apply lower
  apply List.all_eq_true.mpr
  intro b hb
  exact List.all_eq_true.mp h b (contains b hb)

theorem six : weight 95 = 6 ∧ weight 119 = 6 := by decide +kernel

-- Set-theoretic progress when the verifier reveals a failed obligation.
-- A repair that only satisfies the disclosed examples need not yet be universal.
def live (bad : α → β → Prop) (seen : β → Prop) (p : α) :=
  ∀ e, seen e → ¬ bad p e

theorem cut (bad : α → β → Prop) (seen : β → Prop) (p : α) (e : β)
    (ok : live bad seen p) (miss : bad p e) :
    ¬ seen e ∧ ¬ live bad (fun x => seen x ∨ x = e) p ∧
    (∀ q, live bad (fun x => seen x ∨ x = e) q → live bad seen q) ∧
    (∀ q, (∀ x, ¬ bad q x) → live bad (fun x => seen x ∨ x = e) q) := by
  exact ⟨fun known => ok e known miss, fun next => next e (.inr rfl) miss,
         fun _ next x hx => next x (.inl hx), fun _ perfect x _ => perfect x⟩

structure Step where
  memory : Nat
  code : Program

-- Independently enforce stop-on-success, the cap, cumulative real witnesses
-- and non-regression on the guarded trajectory. Counts has no disclosed pairs.
def replay (pairs : List Pair) (l : Layout) (arm : Nat)
    (before previous fuel : Nat) : List Step → Bool
  | [] => before == 0 || fuel == 0
  | s :: rest =>
    let after := misses pairs l s.code
    let taught := (List.range 7).any fun i =>
      before.testBit i && s.memory == (previous ||| 2^i)
    let valid := if arm == 0 then s.memory == 0 else taught
    before != 0 && fuel != 0 && valid &&
      (arm != 2 || (s.memory != previous && accepts s.memory after)) &&
      replay pairs l arm after s.memory (fuel-1) rest

abbrev Run := Program × List Step

def checked (pairs : List Pair) (l : Layout) (arm : Nat) (r : Run) : Bool :=
  replay pairs l arm (misses pairs l r.1) 0 3 r.2

def solved (pairs : List Pair) (l : Layout) (r : Run) : Bool :=
  let last := (r.2.map Step.code).getLast?.getD r.1
  misses pairs l last == 0

end Repair
