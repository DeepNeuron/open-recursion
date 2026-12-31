import Order
namespace Provisional

-- Each compatible past mechanism and assignment to all the OTHER free
-- inputs gives one pair of worlds. Toggle the remaining optional input.
theorem pair {V : Type} {E : V → V → Prop} (D : V → Prop)
    (wf : WellFounded (fun y x => Path E x y)) (bits : V → Prop) (i : V)
    (a : hits E D i) (m : ¬ maximal E (hits E D) i) :
    ∃ off on : V → Prop,
      hits E off = hits E D ∧ hits E on = hits E D ∧
      ¬ off i ∧ on i ∧ (∀ j, j ≠ i → (off j ↔ on j)) := by
  refine ⟨choose E (hits E D) (fun j => j ≠ i ∧ bits j),
          choose E (hits E D) (fun j => j = i ∨ bits j),
          freeChoice wf _, freeChoice wf _, ?_, ?_, ?_⟩
  · simp [optionalBit a m]
  · simp [optionalBit a m]
  · intro j ne
    simp [choose, ne]

-- Unnormalized integer weights. Each independent edge contributes
-- yes or no. All other factors in a compatible pair are common.
def pooled (factor : Nat) (contexts : List Nat) :=
  (contexts.map (fun w => factor * w)).sum

theorem pool (a : Nat) (xs : List Nat) : pooled a xs = a * xs.sum := by
  unfold pooled
  induction xs <;> simp_all [Nat.mul_add]

theorem posteriorOdds (yes no : Nat) (contexts : List Nat) :
    pooled yes contexts * (yes + no) =
    yes * (pooled yes contexts + pooled no contexts) := by
  simp only [pool]
  rw [← Nat.add_mul, Nat.mul_assoc, Nat.mul_comm contexts.sum]

def weight (yes no : Nat) : List Bool → Nat
  | [] => 1
  | b::bs => (if b then yes else no) * weight yes no bs

def assignments : Nat → List (List Bool)
  | 0 => [[]]
  | k+1 => (assignments k).map (false :: ·) ++ (assignments k).map (true :: ·)

private theorem plus (xs ys : List Nat) : (xs ++ ys).sum = xs.sum + ys.sum := by
  induction xs <;> simp_all [Nat.add_assoc]

theorem norm (yes no k : Nat) :
    ((assignments k).map (weight yes no)).sum = (yes + no)^k := by
  induction k with
  | zero => simp [assignments,weight]
  | succ k ih =>
    have low := pool no ((assignments k).map (weight yes no))
    have high := pool yes ((assignments k).map (weight yes no))
    simp only [pooled, List.map_map, Function.comp_def, ih] at low high
    simp only [assignments, List.map_append, plus, List.map_map,
      Function.comp_def, weight, Bool.false_eq_true, ↓reduceIte]
    rw [low, high, ← Nat.add_mul, Nat.add_comm no yes, Nat.mul_comm, Nat.pow_succ]

-- Once the next isolated bit is known, its weight cancels.
theorem revision (yes no : Nat) (b : Bool) (bs : List Bool) :
    weight yes no (b::bs) * (yes + no)^bs.length =
    weight yes no bs * pooled (if b then yes else no)
      ((assignments bs.length).map (weight yes no)) := by
  rw [weight,pool,norm,Nat.mul_assoc,Nat.mul_left_comm]

-- Two earlier sites, visible false and hidden true. In one world
-- the present copies false directly. In the other it copies true
-- and only the extra hidden edge transmits the visible pulse.
def wire (hidden i j : Bool) := hidden = true ∧ i = false ∧ j = true
def donor (hidden i : Bool) := i = hidden
def visible (hidden : Bool) : Prop := hits (wire hidden) (donor hidden) false

theorem bothReact (hidden : Bool) : visible hidden := by
  cases hidden
  · exact localHit rfl
  · exact ⟨true, .relay .inject ⟨rfl,rfl,rfl⟩, rfl⟩

-- There are no other visible earlier sites to clamp, so isolation
-- yields the very same response.
theorem hiddenRelay (read : Prop → Prop) :
    ¬ ∀ h, read (visible h) ↔ donor h false := by
  intro ok
  have eq := propext (iff_of_true (bothReact false) (bothReact true))
  have wrong : read (visible true) := eq ▸ (ok false).mpr rfl
  exact Bool.false_ne_true ((ok true).mp wrong)

end Provisional
