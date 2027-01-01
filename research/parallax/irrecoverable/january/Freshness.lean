import January

namespace Freshness
open January

-- A log is a sequence of nonempty delivery batches for one fixed open read.
-- The theorems also allow empty lists. We reuse January's exact grading rule.
abbrev Log := List (List Side)

def answers (xs : Log) : List Answer := xs.flatten.map fun s => (1, s)
def review (xs : Log) : Grade := grade false 1 (answers xs)

structure Query where
  stream : String
  cut : Nat
  deriving DecidableEq

structure Head where
  query : Query
  log : Log

-- Positive standing needs closure. An observed contradiction already
-- survives every continuation in this append-only model.
def partialView (log : Log) : Option Grade :=
  if review log = .conflict then some .conflict else none

def localView (issued kept : Log) : Option Grade :=
  if issued.IsPrefix kept then partialView kept
  else if kept.IsPrefix issued then partialView issued
  else some .inconsistent

def current (q : Query) (issued kept : Log) (trusted : Option Head) : Option Grade :=
  match trusted with
  | none => localView issued kept
  | some h =>
    if h.query = q then
      if issued.IsPrefix h.log ∧ kept.IsPrefix h.log then some (review h.log)
      else some .inconsistent
    else localView issued kept

-- The head comes from the verifier, never from the presenter.
def present (q : Query) (issued kept : Log) (trusted : Option Head) :=
  (review issued, current q issued kept trusted)

theorem history_fixed (q : Query) (issued kept : Log) (h : Option Head) :
    (present q issued kept h).1 = review issued := rfl

theorem conflict_survives (xs ys : Log) (a : Side.A ∈ xs.flatten) (b : Side.B ∈ xs.flatten) :
    review (xs ++ ys) = .conflict := by
  apply January.conflict 1 _ (a := (1, .A)) (b := (1, .B))
  · unfold answers
    rw [List.flatten_append]
    exact List.mem_map_of_mem (List.mem_append_left _ a)
  · unfold answers
    rw [List.flatten_append]
    exact List.mem_map_of_mem (List.mem_append_left _ b)
  · decide

-- Every positive prefix admits a continuation that removes its grant.
theorem open_can_change (xs : Log) (s t : Side) (ne : s ≠ t)
    (selected : review xs = .selected s) :
    review (xs ++ [[t]]) = .conflict := by
  have mem := January.selected_mem 1 (answers xs) s selected
  apply January.conflict 1 _ (a := (1, s)) (b := (1, t))
  · simp [answers, List.flatten_append, List.map_append] at mem ⊢
    exact Or.inl mem
  · simp [answers]
  · simp [ne]

-- Even supplying the exact final receipt count cannot distinguish these worlds.
theorem count_insufficient :
    ¬ ∃ judge : Log → Nat → Grade, ∀ old suffix : Log,
      judge old (old ++ suffix).length = review (old ++ suffix) := by
  rintro ⟨judge, h⟩
  have agree := h [[.A, .A]] [[.A]]
  have disagree := h [[.A, .A]] [[.B]]
  have same : review [[.A, .A], [.A]] = review [[.A, .A], [.B]] := agree.symm.trans disagree
  revert same
  decide

theorem local_never_selects (issued kept : Log) (s : Side) :
    localView issued kept ≠ some (.selected s) := by
  unfold localView partialView
  repeat' first | split | simp

theorem standalone (q : Query) (xs : Log) (s : Side) (h : review xs = .selected s) :
    present q xs [] none = (.selected s, none) := by
  have nonempty : xs ≠ [] := by rintro rfl; contradiction
  simp [present, current, localView, partialView, h, nonempty]

theorem known_conflict (q : Query) (issued kept : Log) (p : issued.IsPrefix kept)
    (bad : review kept = .conflict) :
    present q issued kept none = (review issued, some .conflict) := by
  simp [present, current, localView, p, partialView, bad]

-- Freshness is relative to the verifier's named cut and stream.
theorem earns_selection (q : Query) (issued kept : Log) (trusted : Option Head) (s : Side) :
    current q issued kept trusted = some (.selected s) ↔
      ∃ h : Head, trusted = some h ∧ h.query = q ∧ issued.IsPrefix h.log ∧
        kept.IsPrefix h.log ∧ review h.log = .selected s := by
  cases trusted with
  | none => simp [current, local_never_selects]
  | some h =>
    by_cases same : h.query = q
    · by_cases ok : issued.IsPrefix h.log ∧ kept.IsPrefix h.log
      · simp [current, same, ok.1, ok.2]
      · simp [current, same, ok]
        exact fun a b => False.elim (ok ⟨a,b⟩)
    · simp [current, same, local_never_selects]

-- Completeness at q is a substantive premise about the actual history.
theorem complete_at_cut (q : Query) (issued kept actual : Log) (h : Head)
    (bound : h.query = q) (complete : h.log = actual)
    (past : issued.IsPrefix actual) (cache : kept.IsPrefix actual) :
    present q issued kept (some h) = (review issued, some (review actual)) := by
  simp [present, current, bound, complete, past, cache]

#print axioms history_fixed
#print axioms conflict_survives
#print axioms open_can_change
#print axioms count_insufficient
#print axioms local_never_selects
#print axioms standalone
#print axioms known_conflict
#print axioms earns_selection
#print axioms complete_at_cut
end Freshness

namespace Freshness
open January Lean

-- A compatible head can withdraw a selection but cannot reverse it.
theorem no_flip (q : Query) (issued kept : Log) (head : Option Head) (s t : Side)
    (old : review issued = .selected s)
    (now : current q issued kept head = some (.selected t)) : s = t := by
  obtain ⟨h, _, _, ⟨suffix, eq⟩, _, selected⟩ := (earns_selection q issued kept head t).mp now
  have before := January.selected_mem 1 (answers issued) s old
  have after := January.selected_mem 1 (answers h.log) t selected
  have carried : (1, s) ∈ answers h.log := by
    rw [← eq]
    unfold answers
    rw [List.flatten_append, List.map_append]
    exact List.mem_append_left _ before
  by_cases same : s = t
  · exact same
  · have bad := January.conflict 1 _ carried after (by simp [same])
    unfold review at selected
    rw [bad] at selected
    contradiction

-- No self-certification. The exact same claimed checkpoint can be a
-- complete log in one world and a strict prefix in the other.
theorem cannot_certify_own_completeness (q : Query) :
    ¬ ∃ check : Head → Bool, ∀ h : Head, h.query = q → ∀ actual : Log,
      h.log.IsPrefix actual → (check h = true ↔ h.log = actual) := by
  rintro ⟨check, spec⟩
  let h : Head := ⟨q, [[.A, .A]]⟩
  have yes := (spec h rfl h.log (List.prefix_refl _)).mpr rfl
  have impossible := (spec h rfl (h.log ++ [[.B]]) (List.prefix_append _ _)).mp yes
  have len := congrArg List.length impossible
  simp at len

#print axioms cannot_certify_own_completeness
#print axioms no_flip

structure RawHead where
  stream : String
  cut : Nat
  batches : List String
  deriving FromJson

structure Row where
  id : String
  issued : List String
  retained : List String
  head : Option RawHead
  atIssue : String
  current : String
  deriving FromJson

def parseLog (input : List String) : Except String Log :=
  input.mapM fun batch => do
    if batch.isEmpty then throw "empty delivery"
    batch.toList.mapM fun c => match c with
      | 'A' => pure Side.A
      | 'B' => pure Side.B
      | _ => throw "invalid lineage"

def checkRows (input : String) : Except String Nat := do
  let rows : List Row ← fromJson? (← Json.parse input)
  let q : Query := ⟨"task-7/commit-reader/r1", 2⟩
  for row in rows do
    let issued ← parseLog row.issued
    if issued.isEmpty then throw "empty issuance"
    let kept ← parseLog row.retained
    -- Only the verifier's head enters the judgment. Ignore holder claims.
    let head ← row.head.mapM fun h => do
      return Head.mk ⟨h.stream, h.cut⟩ (← parseLog h.batches)
    let (old, now) := present q issued kept head
    if label old != row.atIssue || (now.map label).getD "unestablished" != row.current then
      throw s!"freshness disagreement in {row.id}"
  if rows.length != 19 then throw "unexpected freshness matrix size"
  return rows.length

#eval show IO Unit from do
  let data ← IO.FS.readFile "january/freshness.json"
  match checkRows data with
  | .ok n => IO.println s!"Lean matched both findings for {n} presentations before epoch expansion."
  | .error e => throw (IO.userError e)
end Freshness
