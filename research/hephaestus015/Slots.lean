import Future

namespace Slots

abbrev World := Fin 8
abbrev Slot := Fin 4
abbrev Table := Fin 256
abbrev Design := Slot → Table

/-- Worlds are numbered 4x + 2y + z. Bit w is the reading in world w. -/
def raw (i : Slot) : Table :=
  match i.val with
  | 0 => 150
  | 1 => 204
  | 2 => 170
  | _ => 102

def change (slot : Slot) (q : Table) : Design :=
  fun i => if i = slot then q else raw i

def bit (q : Table) (w : World) : Nat := (q.val >>> w.val) &&& 1

def word (d : Design) (w : World) : Nat :=
  bit (d 0) w + 2 * bit (d 1) w + 4 * bit (d 2) w + 8 * bit (d 3) w

def observe (d : Design) (lost : Slot) (w : World) : Nat :=
  word d w &&& (15 - 2 ^ lost.val)

abbrev Robust (d : Design) := ∀ i : Slot, ∀ u v : World,
  observe d i u = observe d i v → u = v

theorem meaning (d : Design) :
    Robust d ↔ ∀ i, Future.AllDecisions (observe d i) id := by
  simp only [Future.full_iff]

def winner (slot : Slot) (q : Table) : Bool :=
  match slot.val with
  | 0 => false
  | 1 => q == 90 || q == 165
  | 2 => q == 60 || q == 195
  | _ => q == 15 || q == 240

set_option maxRecDepth 8192
set_option maxHeartbeats 4000000
theorem sufficient : ∀ i : Slot, ∀ q : Table,
    winner i q = true → Robust (change i q) := by decide

theorem necessary : ∀ i : Slot, ∀ q : Table,
    Robust (change i q) → winner i q = true := by decide

theorem all_goals (i : Slot) (q : Table) :
    (∀ e, Future.AllDecisions (observe (change i q) e) id) ↔ winner i q = true := by
  rw [← meaning]
  exact ⟨necessary i q, sufficient i q⟩

theorem raw_profile :
    (∀ u v : World, word raw u = word raw v → u = v) ∧
    (∀ u v : World, observe raw 0 u = observe raw 0 v ↔ u.val % 4 = v.val % 4) ∧
    (∀ i : Slot, i ≠ 0 → ∀ u v : World, observe raw i u = observe raw i v → u = v) := by
  decide

theorem no_copy : ∀ i j : Slot, ∀ q : Table,
    (q = raw j ∨ q.val + (raw j).val = 255) → winner i q = false := by decide

theorem strict_improvement (i : Slot) (q : Table) (h : winner i q = true) :
    (∀ e, Future.AllDecisions (observe (change i q) e) (observe raw e)) ∧
    ¬ Future.AllDecisions (observe raw 0) (observe (change i q) 0) := by
  constructor
  · intro e action policy
    exact (all_goals i q).mpr h e action (policy ∘ observe raw e)
  · intro back
    obtain ⟨d, hd⟩ := (Future.simulation_iff _ _).mpr back
    have collision : observe raw 0 0 = observe raw 0 4 := by decide
    have same := (hd 0).symm.trans ((congrArg d collision).trans (hd 4))
    exact (by decide : (0 : World) ≠ 4) (sufficient i q h 0 0 4 same)

/-- A known erasure and an undisclosed wrong reading are different models. -/
theorem error_witness : ∀ i : Slot, ∀ q : Table, winner i q = true →
    let v : World := if i = 1 then 2 else 1
    let a : Slot := if i = 3 then 2 else 3
    v ≠ 0 ∧ (word (change i q) 0 ^^^ (2 ^ a.val)) = (word (change i q) v ^^^ 1) := by
  decide

#print axioms sufficient
#print axioms necessary
#print axioms all_goals
#print axioms raw_profile
#print axioms no_copy
#print axioms strict_improvement
#print axioms error_witness
end Slots
