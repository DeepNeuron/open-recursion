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

-- PARALLAX — The Geometry of Epistemic Retraction
-- Each step delivers *new* answers for one target read. Keep the answer's
-- own read tag intact so that a replay at a different read still fails.
abbrev Store := Nat → List Answer

def add (db : Store) (batch : Snapshot) : Store :=
  fun n => if n = batch.read then db n ++ batch.answers else db n

def issue (source : String) (db : Store) : List Snapshot → List Receipt
  | [] => []
  | b :: bs =>
    let next := add db b
    receipt source { b with answers := next b.read } :: issue source next bs

theorem frozen_prefix (source : String) (db : Store) (past future : List Snapshot) :
    (issue source db past).IsPrefix (issue source db (past ++ future)) := by
  induction past generalizing db with
  | nil => exact ⟨_, rfl⟩
  | cons b bs ih =>
    exact List.cons_prefix_cons.mpr ⟨rfl, ih (add db b)⟩

theorem other_read (db : Store) (b : Snapshot) (n : Nat) (h : n ≠ b.read) :
    add db b n = db n := by simp [add, h]

-- A selection implies that the corresponding answer is already on file.
theorem selected_mem (n : Nat) (xs : List Answer) (s : Side)
    (h : grade false n xs = .selected s) : (n, s) ∈ xs := by
  cases xs with
  | nil => contradiction
  | cons x rest =>
    simp only [grade, Bool.false_eq_true, ↓reduceIte] at h
    split at h
    · split at h
      · rename_i he
        injection h with hs
        exact List.mem_cons.mpr (.inl (Prod.ext he.symm hs.symm))
      · contradiction
    · contradiction

-- The very next receipt for this open read retracts either selected side.
theorem late_retracts (source : String) (db : Store) (n : Nat) (s t : Side)
    (was : grade false n (db n) = .selected s) (different : s ≠ t)
    (batch : List Answer) (arrived : (n, t) ∈ batch) (rest : List Snapshot) :
    let b : Snapshot := ⟨n, false, batch⟩
    issue source db (b :: rest) = ⟨n, source, .conflict⟩ :: issue source (add db b) rest := by
  have bad : grade false n (db n ++ batch) = .conflict :=
    conflict n _ (List.mem_append_left _ (selected_mem n _ s was))
      (List.mem_append_right _ arrived) (by simp [different])
  simp [issue, receipt, add, bad]

-- Once opposite selections coexist, *any* further deliveries preserve the
-- conflict on this open read, even when reads are interleaved.
theorem persists (db : Store) (n : Nat) (future : List Snapshot)
    (a : (n, Side.A) ∈ db n) (b : (n, Side.B) ∈ db n) :
    grade false n (future.foldl add db n) = .conflict := by
  induction future generalizing db with
  | nil => exact conflict n _ a b (by simp)
  | cons x xs ih =>
    apply ih (add db x)
    · simp [add]; split <;> simp [a]
    · simp [add]; split <;> simp [b]

-- Support equality forgets both arrival order and duplicate counts.
theorem same_support (n : Nat) (xs ys : List Answer)
    (same : ∀ z, z ∈ xs ↔ z ∈ ys) :
    grade false n xs = grade false n ys := by
  cases xs with
  | nil =>
    have h := List.eq_nil_iff_forall_not_mem.mpr (fun z hz => List.not_mem_nil ((same z).mpr hz))
    rw [h]
  | cons x xs =>
    have hx := (same x).mp List.mem_cons_self
    cases ys with
    | nil => contradiction
    | cons y ys =>
      by_cases uniform : ∀ z ∈ x :: xs, z = x
      · have hy := uniform y ((same y).mpr List.mem_cons_self)
        subst y
        have left : (xs.all fun z => decide (z = x)) = true :=
          List.all_eq_true.mpr fun z hz => decide_eq_true (uniform z (List.mem_cons_of_mem _ hz))
        have right : (ys.all fun z => decide (z = x)) = true :=
          List.all_eq_true.mpr fun z hz =>
            decide_eq_true (uniform z ((same z).mpr (List.mem_cons_of_mem _ hz)))
        simp [grade, left, right]
      · have witness : ∃ z ∈ x :: xs, z ≠ x := by
          apply Classical.byContradiction
          intro none
          exact uniform fun z hz => Classical.byContradiction fun ne => none ⟨z, hz, ne⟩
        obtain ⟨z, mem, ne⟩ := witness
        exact (conflict n _ mem List.mem_cons_self ne).trans
          (conflict n _ ((same z).mp mem) hx ne).symm

-- A | BA and AB | A share the ordered evidence and receipt count.
-- Erasing the delivery boundaries loses even the first receipt's grade.
theorem no_reconstruction (n : Nat) :
    ¬ ∃ recover : List Answer → Nat → List Grade,
      ∀ batches : List (List Answer),
        recover batches.flatten batches.length =
          (issue "reader" (fun _ => []) (batches.map fun xs => ⟨n, false, xs⟩)).map Receipt.finding := by
  rintro ⟨recover, h⟩
  have first := h [[(n, .A)], [(n, .B), (n, .A)]]
  have second := h [[(n, .A), (n, .B)], [(n, .A)]]
  simp [issue, add, receipt, grade] at first second
  rw [first] at second
  contradiction

#print axioms no_reconstruction
#print axioms frozen_prefix
#print axioms other_read
#print axioms selected_mem
#print axioms late_retracts
#print axioms persists
#print axioms same_support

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
    if (issue "task-7/commit-reader" (fun _ => []) steps).map (label ∘ Receipt.finding) != v.steps.map Row.expect then
      throw s!"disagreement in {v.family}/{v.variant}"
    count := count + steps.length
  if vectors.length != 17 || count != 38 then throw "unexpected matrix size"
  return count

end January

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected a vector file")
  match January.check (← IO.FS.readFile path) with
  | .ok n => IO.println s!"Lean matched {n} receipt grades before epoch expansion."
  | .error e => throw (IO.userError e)
