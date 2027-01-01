import Uncertainty
import Lean.Data.Json

namespace January

-- The fixture supplies two valid candidates. Only read and lineage vary
-- within a trace. Task, source, epoch and checkpoint validation stay in Python.
inductive Side where | A | B
  deriving DecidableEq, Repr

abbrev Answer := Nat × Side
inductive Grade where
  | closed | silent | conflict | stale | inconsistent | selected (side : Side)
  deriving DecidableEq, Repr

def grade (closed : Bool) (atRead : Nat) : List Answer → Grade
  | [] => if closed then .closed else .silent
  | x :: xs =>
    if closed then .inconsistent
    else if xs.all (fun y => decide (y = x)) then
      if x.1 = atRead then .selected x.2 else .stale
    else .conflict

def grantsScope (g : Grade) (side : Side) : Prop := g = .selected side

theorem withheld {g : Grade} (h : g = .closed ∨ g = .silent ∨ g = .conflict ∨ g = .stale) :
    ∀ s, ¬ grantsScope g s := by
  rcases h with rfl | rfl | rfl | rfl <;> simp [grantsScope]

-- In the closed archive the same local record is compatible with either lineage.
theorem closed_archive {R : Type} (record : R) (n : Nat) :
    grade true n [] = .closed ∧
    ¬ ∃ decode : R → Side, ∀ s : Side, decode record = s := by
  refine ⟨rfl, ?_⟩
  exact Irrecoverable.cannot_identify (fun _ : Side => record) id
    (x := Side.A) (y := Side.B) rfl (by decide)

-- Distinct answers anywhere defeat agreement, regardless of order or multiplicity.
theorem conflict (n : Nat) (xs : List Answer) {a b : Answer}
    (ha : a ∈ xs) (hb : b ∈ xs) (hne : a ≠ b) :
    grade false n xs = .conflict := by
  cases xs with
  | nil => simp at ha
  | cons x rest =>
    have bad : ¬ (rest.all fun y => decide (y = x)) = true := by
      intro all
      have eq : ∀ y ∈ x :: rest, y = x := by
        intro y hy
        rcases List.mem_cons.mp hy with h | h
        · exact h
        · exact of_decide_eq_true (List.all_eq_true.mp all y h)
      exact hne ((eq a ha).trans (eq b hb).symm)
    simp [grade, bad]

-- n observations admit both permanent silence and a first reply at index n.
theorem timeout (n : Nat) :
    grade false n [] = .silent ∧
    ¬ ∃ judge : (Fin n → Option Bool) → Prop, ∀ s,
      judge (Irrecoverable.seen n s) ↔ Irrecoverable.never s :=
  ⟨rfl, Irrecoverable.no_timeout n⟩

theorem exact (n : Nat) (s : Side) (copies : List Answer)
    (same : ∀ y ∈ copies, y = (n, s)) :
    ∀ t, grantsScope (grade false n ((n, s) :: copies)) t ↔ t = s := by
  have ok : (copies.all fun y => decide (y = (n, s))) = true := by
    exact List.all_eq_true.mpr fun y hy => decide_eq_true (same y hy)
  simp [grantsScope, grade, ok, eq_comm]

theorem replay (i j : Nat) (s : Side) (h : i ≠ j) :
    grade false j [(i, s)] = .stale := by
  simp [grade, h]

structure Snapshot where
  read : Nat
  closed : Bool
  answers : List Answer

structure Receipt where
  read : Nat
  requiredSource : String
  finding : Grade

def receipt (source : String) (step : Snapshot) : Receipt :=
  ⟨step.read, source, grade step.closed step.read step.answers⟩

def history (source : String) (steps : List Snapshot) :=
  steps.map (receipt source)

theorem named (source : String) (n : Nat) :
    let r := receipt source ⟨n, true, []⟩
    r.requiredSource = source ∧ r.finding = .closed ∧ ∀ s, ¬ grantsScope r.finding s :=
  ⟨rfl, rfl, withheld (.inl rfl)⟩

theorem later (source : String) (past : List Snapshot) (n : Nat) (s : Side) :
    history source (past ++ [⟨n, false, [(n, s)]⟩]) =
      history source past ++ [⟨n, source, .selected s⟩] := by
  simp [history, receipt, grade]

#print axioms withheld
#print axioms closed_archive
#print axioms conflict
#print axioms timeout
#print axioms exact
#print axioms replay
#print axioms named
#print axioms later

-- Read the same fixtures as the client runner without translating via Python.
open Lean
structure Row where
  read : Nat
  closed : Bool
  answers : List (Nat × String)
  expect : String
  deriving FromJson

structure Vector where
  family : String
  variant : String
  steps : List Row
  deriving FromJson

def parseAnswer (p : Nat × String) : Except String Answer := do
  match p.2 with
  | "A" => return (p.1, .A)
  | "B" => return (p.1, .B)
  | _ => throw "unknown lineage"

def label : Grade → String
  | .closed => "closed"
  | .silent => "silent"
  | .stale => "stale"
  | .conflict => "conflict"
  | .selected .A => "A"
  | .selected .B => "B"
  | .inconsistent => "inconsistent"

def check (input : String) : Except String Nat := do
  let vectors : List Vector ← fromJson? (← Json.parse input)
  let mut count := 0
  for v in vectors do
    let steps ← v.steps.mapM fun r => do
      return Snapshot.mk r.read r.closed (← r.answers.mapM parseAnswer)
    if (history "task-7/commit-reader" steps).map (label ∘ Receipt.finding) != v.steps.map Row.expect then
      throw s!"disagreement in {v.family}/{v.variant}"
    count := count + steps.length
  if vectors.length != 9 || count != 18 then throw "unexpected matrix size"
  return count

end January

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected a vector file")
  match January.check (← IO.FS.readFile path) with
  | .ok n => IO.println s!"Lean matched {n} snapshot grades before epoch expansion."
  | .error e => throw (IO.userError e)
