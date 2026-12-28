import Std
namespace Rejection

/-- Relative to sorted alternatives a < b < c. A bit means the alphabetically
    earlier digit won, independent of the order in which it was displayed. -/
structure Edges where
  ab : Bool
  ac : Bool
  bc : Bool
  deriving DecidableEq, Repr

inductive Rank where
  | abc | acb | bac | bca | cab | cba
  deriving DecidableEq, Repr
open Rank

def prefer : Rank → Edges
  | abc => ⟨true,true,true⟩
  | acb => ⟨true,true,false⟩
  | bac => ⟨false,true,true⟩
  | bca => ⟨false,false,true⟩
  | cab => ⟨true,false,false⟩
  | cba => ⟨false,false,false⟩

def cycle (e : Edges) := e.ab == e.bc && e.ab != e.ac

def decode (f r : Edges) : Option Rank :=
  if f != r || cycle f then none
  else if f.ab then some (if f.bc then abc else if f.ac then acb else cab)
  else some (if f.ac then bac else if f.bc then bca else cba)

theorem sound_complete (f r : Edges) (s : Rank) :
    decode f r = some s ↔ prefer s = f ∧ prefer s = r := by
  by_cases same : f = r
  · subst r
    obtain ⟨a,b,c⟩ := f
    cases s <;> cases a <;> cases b <;> cases c <;> decide
  · simp [decode, same]
    intro h
    exact fun k => same (h.symm.trans k)

theorem obstruction (f r : Edges) :
    decode f r = none ↔ f ≠ r ∨ cycle f = true := by
  by_cases same : f = r
  · subst r
    obtain ⟨a,b,c⟩ := f
    cases a <;> cases b <;> cases c <;> decide
  · simp [decode,same]

theorem unique_order (x y : Rank) (same : prefer x = prefer y) : x = y := by
  have a := (sound_complete (prefer y) (prefer y) x).mpr ⟨same,same⟩
  have b := (sound_complete (prefer y) (prefer y) y).mpr ⟨rfl,rfl⟩
  exact Option.some.inj (a.symm.trans b)

theorem consistent_recovered (s : Rank) :
    decode (prefer s) (prefer s) = some s :=
  (sound_complete _ _ _).mpr ⟨rfl,rfl⟩

/-- A repeated greedy maximum with a fixed score function and tie rule
    preserves the original sorted order of all surviving candidates. -/
theorem filter_order {α : Type} (better : α → α → Prop)
    (rank : List α) (ordered : rank.Pairwise better) (keep : α → Bool) :
    (rank.filter keep).Pairwise better :=
  ordered.filter keep

/-- Observing only the winner of the three-way menu cannot identify
    the order of the other two, even under strict preferences. -/
def first : Rank → Nat
  | abc | acb => 0
  | bac | bca => 1
  | cab | cba => 2

theorem winner_insufficient (s : Rank) :
    ∃ t, first t = first s ∧ prefer t ≠ prefer s := by
  cases s
  · exact ⟨acb,by decide⟩
  · exact ⟨abc,by decide⟩
  · exact ⟨bca,by decide⟩
  · exact ⟨bac,by decide⟩
  · exact ⟨cba,by decide⟩
  · exact ⟨cab,by decide⟩

/-- One returned rank scores at most one hit when the obsolete digit
    is varied over all alternatives and the readout is independent of it. -/
theorem fixed_hits_once (s : Rank) :
    ([0,1,2].filter (fun x => x == first s)).length = 1 := by
  cases s <;> decide

/-- Additional finite identity. Distance from six observations to the
    nearest strict order without declaring that order to be the truth. -/
def hamming (x y : Edges) : Nat :=
  (x.ab != y.ab).toNat + (x.ac != y.ac).toNat + (x.bc != y.bc).toNat

def edits (f r : Edges) (s : Rank) : Nat :=
  hamming f (prefer s) + hamming r (prefer s)

def nearest (f r : Edges) : Nat :=
  let cost := edits f r
  min (min (min (cost abc) (cost acb)) (min (cost bac) (cost bca)))
    (min (cost cab) (cost cba))

/-- Every disagreement between orientations costs one change. If all
    orientations agree but form a cycle, both copies of one edge must flip. -/
theorem repair_cost (f r : Edges) :
    nearest f r = hamming f r + (if f = r ∧ cycle f = true then 2 else 0) := by
  obtain ⟨a,b,c⟩ := f
  obtain ⟨d,e,g⟩ := r
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> cases g <;> decide

end Rejection
