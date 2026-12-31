import Std

/-! Client-side role presence after validating an artifact inventory.
A row contains the roles of the artifacts in fixed ID order. The caller
supplies all admissible rows for that snapshot. No assumption of independence. -/
namespace JointCoverage

inductive Verdict where
  | covered
  | missing
  | unclear
  deriving Repr, DecidableEq

open Verdict
abbrev Row := List Nat

def covers (required row : Row) : Bool :=
  required.all (fun role => row.contains role)

/-- ready includes final inventory, ID and role validation and completeness. -/
def check (ready : Bool) (required : Row) (rows : List Row) : Verdict :=
  if !ready || required.isEmpty || rows.isEmpty then unclear
  else if rows.all (covers required) then covered
  else if rows.any (covers required) then unclear
  else missing

def HasAll (required row : Row) : Prop :=
  ∀ role ∈ required, role ∈ row

theorem covers_iff (req row : Row) : covers req row = true ↔ HasAll req row := by
  simp [covers, List.all_eq_true, HasAll]

theorem abstain (ready : Bool) (req : Row) (rows : List Row)
    (h : ready = false ∨ req = [] ∨ rows = []) : check ready req rows = unclear := by
  rcases h with h | h | h <;> simp [check, h]

variable {req : Row} {rows : List Row}

theorem covered_iff (hr : req ≠ []) (hw : rows ≠ []) :
    check true req rows = covered ↔ ∀ row ∈ rows, HasAll req row := by
  have eq : (∀ row ∈ rows, HasAll req row) ↔ rows.all (covers req) = true := by
    simp [List.all_eq_true, covers_iff]
  rw [eq]
  cases h : rows.all (covers req) <;> cases k : rows.any (covers req) <;>
    simp [check, hr, hw, h, k]

theorem missing_iff (hr : req ≠ []) (hw : rows ≠ []) :
    check true req rows = missing ↔ ∀ row ∈ rows, ¬ HasAll req row := by
  obtain ⟨x, hx⟩ := List.exists_mem_of_ne_nil rows hw
  have eq : (∀ row ∈ rows, ¬ HasAll req row) ↔ rows.any (covers req) = false := by
    simp [List.any_eq_false, covers_iff]
  rw [eq]
  cases h : rows.all (covers req) with
  | false => cases k : rows.any (covers req) <;> simp [check, hr, hw, h, k]
  | true =>
    have k : rows.any (covers req) = true :=
      List.any_eq_true.mpr ⟨x, hx, List.all_eq_true.mp h x hx⟩
    simp [check, hr, hw, h, k]

/-- For a complete valid family, an abstention has conflicting witnesses.
Thus further decisive answers cannot be sound for every admissible row. -/
theorem unclear_iff (hr : req ≠ []) (hw : rows ≠ []) :
    check true req rows = unclear ↔
      (∃ x ∈ rows, HasAll req x) ∧ (∃ y ∈ rows, ¬ HasAll req y) := by
  have eq : check true req rows = unclear ↔
      check true req rows ≠ missing ∧ check true req rows ≠ covered := by
    cases check true req rows <;> decide
  simp only [eq, ne_eq, missing_iff hr hw, covered_iff hr hw]
  simp only [Classical.not_forall, Classical.not_imp, Classical.not_not, exists_prop]

-- Identical possibilities at each ID can force opposite conclusions.
def swapped : List Row := [[0, 1], [1, 0]]
def duplicates : List Row := [[0, 0], [1, 1]]

def possible (rows : List Row) (i role : Nat) : Prop :=
  ∃ row ∈ rows, row[i]? = some role

theorem same_marginals (i role : Nat) :
    possible swapped i role ↔ possible duplicates i role := by
  cases i with
  | zero => simp [possible, swapped, duplicates]
  | succ i =>
    cases i <;> simp [possible, swapped, duplicates, or_comm]

theorem opposite :
    check true [0, 1] swapped = covered ∧ check true [0, 1] duplicates = missing := by
  decide

/- Exact finite check. 0 = checklist, 1 = sign-off, 2 = known unrelated.
A simplified strict baseline on this two-ID panel can decide only when
each ID has a fixed label and neither required label is duplicated.
The JS replay tests the actual interceptor separately. -/
namespace Panel

def worlds : List Row :=
  [[0,0], [0,1], [0,2], [1,0], [1,1], [1,2], [2,0], [2,1], [2,2]]

def families : List Row → List (List Row)
  | [] => [[]]
  | x :: xs =>
    let rest := families xs
    rest ++ rest.map (x :: ·)

-- Put the first world in the least significant bit, matching panel.mjs.
def panel := (families worlds.reverse).drop 1

def strict : List Row → Verdict
  | [[0,1]] | [[1,0]] => covered
  | [[0,2]] | [[1,2]] | [[2,0]] | [[2,1]] | [[2,2]] => missing
  | _ => unclear

-- Preserved decisions, recovered covered, recovered missing, mixed, conflicts.
abbrev Counts := Nat × Nat × Nat × Nat × Nat

def classify (acc : Counts) (xs : List Row) : Counts :=
  let (p, c, m, u, bad) := acc
  match strict xs, check true [0, 1] xs with
  | covered, covered | missing, missing => (p+1, c, m, u, bad)
  | unclear, covered => (p, c+1, m, u, bad)
  | unclear, missing => (p, c, m+1, u, bad)
  | unclear, unclear => (p, c, m, u+1, bad)
  | _, _ => (p, c, m, u, bad+1)

set_option maxRecDepth 8192 in
set_option maxHeartbeats 4000000 in
theorem recovery :
    panel.foldl classify (0,0,0,0,0) = (7,1,122,381,0) := by
  decide +kernel

end Panel
end JointCoverage

-- Emit both verdicts for a row-by-row comparison with the JavaScript replay.
open JointCoverage in
def main : IO Unit := do
  let label : Verdict → String
    | .covered => "covered"
    | .missing => "missing"
    | .unclear => "unclear"
  for xs in Panel.panel do
    IO.println s!"{label (Panel.strict xs)} {label (check true [0, 1] xs)}"
