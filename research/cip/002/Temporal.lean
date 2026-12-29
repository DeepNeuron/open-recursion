import Std

/- provenance: chatgpt; requested_by: deep-prasad; model: gpt-6.2;
   date: 2026-12-26; limitation_origin: unknown.
   Pure offline abstract model; no authentication, authority or enforcement. -/
namespace CIP002

inductive Kind where | ancestry | control
  deriving DecidableEq, Repr
inductive Status where | declared | verified | contested | withdrawn
  deriving DecidableEq, Repr
structure Key where
  source : Nat
  target : Nat
  scope : Nat
  axis : Nat
  kind : Kind
  deriving DecidableEq, Repr
structure Event where
  edge : Nat
  key : Key
  revision : Nat
  observedAt : Nat
  start : Nat
  stop : Option Nat
  status : Status
  strength : Nat
  evidence : Nat
  deriving DecidableEq, Repr

abbrev History := List Event

def shape (e : Event) : Bool :=
  decide (e.key.source ≠ e.key.target ∧ e.key.axis < 6 ∧ e.evidence > 0) &&
  (match e.stop with | none => true | some z => decide (e.start < z)) &&
  (if e.key.kind = .ancestry then e.strength == 0
    else if e.status = .verified then decide (0 < e.strength) else true)

def lastEvent (h : History) (id : Nat) : Option Event :=
  h.reverse.find? (fun e => e.edge == id)

def acceptable (h : History) (e : Event) : Bool :=
  shape e &&
  (match h.getLast? with | none => true | some p => decide (p.observedAt ≤ e.observedAt)) &&
  (match lastEvent h e.edge with
    | none => e.revision == 0
    | some p => decide (p.key = e.key ∧ e.revision = p.revision + 1))

def admit (h : History) (e : Event) : Option History :=
  if acceptable h e then some (h ++ [e]) else none

def step (h : Option History) (e : Event) : Option History :=
  h.bind (fun l => admit l e)

def replay (h : History) : Option History := h.foldl step (some [])

def visibleAt (e : Event) (id t k : Nat) : Bool :=
  e.edge == id && decide (e.observedAt ≤ k) && decide (e.start ≤ t)

def select (h : History) (id t k : Nat) : Option Event :=
  h.reverse.find? (fun e => visibleAt e id t k)

inductive Reading where
  | unrecorded | inactive | uncertain | ancestry | control (strength : Nat)
  deriving DecidableEq, Repr

def expired (e : Event) (t : Nat) : Bool :=
  match e.stop with | none => false | some z => decide (z ≤ t)

def reading (e : Event) (t : Nat) : Reading :=
  if expired e t then .inactive
  else match e.status with
    | .withdrawn => .inactive
    | .declared | .contested => .uncertain
    | .verified => if e.key.kind = .ancestry then .ancestry else .control e.strength

def rawView (h : History) (id t k : Nat) : Reading :=
  match select h id t k with
  | none => .unrecorded
  | some e => reading e t

def view (h : History) (id t k : Nat) : Option Reading :=
  (replay h).map (fun l => rawView l id t k)

def hop (h : History) (t k scope axis src : Nat) (seen : List Nat) (e : Event) : Bool :=
  decide (select h e.edge t k = some e ∧ e.key.source = src ∧
    e.key.scope = scope ∧ e.key.axis = axis ∧ e.key.kind = .control ∧
    reading e t = .control e.strength ∧ 0 < e.strength ∧ e.key.target ∉ seen)

def chain (h : History) (t k scope axis src target : Nat)
    (seen : List Nat) : List Event → Bool
  | [] => src == target
  | e :: es => hop h t k scope axis src seen e &&
    chain h t k scope axis e.key.target target (e.key.target :: seen) es

-- No numeric identity element pretending to be an empty path.
def pathMin : List Event → Option Nat
  | [] => none
  | e :: es => some (match pathMin es with | none => e.strength | some n => min e.strength n)

def pathBound (h : History) (t k scope axis src target : Nat)
    (path : List Event) : Option Nat :=
  match replay h with
  | none => none
  | some l => if chain l t k scope axis src target [src] path then pathMin path else none

theorem admit_prefix {h : History} {e : Event} {out : History}
    (ok : admit h e = some out) : out = h ++ [e] := by
  unfold admit at ok
  split at ok
  · exact (Option.some.inj ok).symm
  · contradiction

theorem admit_retains {h out : History} {e p : Event}
    (ok : admit h e = some out) (old : p ∈ h) : p ∈ out := by
  rw [admit_prefix ok]
  exact List.mem_append_left [e] old

theorem replay_append (h : History) (e : Event) :
    replay (h ++ [e]) = step (replay h) e := by
  simp [replay, List.foldl_append]

theorem replay_valid_append {h : History} {e : Event}
    (ok : replay h = some h) (a : acceptable h e = true) :
    replay (h ++ [e]) = some (h ++ [e]) := by
  rw [replay_append, ok]
  simp [step, admit, a]

theorem replay_invalid_append {h : History} {e : Event}
    (bad : replay h = none) : replay (h ++ [e]) = none := by
  rw [replay_append, bad]
  rfl

theorem replay_refused_append {h : History} {e : Event}
    (ok : replay h = some h) (bad : acceptable h e = false) :
    replay (h ++ [e]) = none := by
  rw [replay_append, ok]
  simp [step, admit, bad]

theorem select_append (h : History) (e : Event) (id t k : Nat) :
    select (h ++ [e]) id t k =
    if visibleAt e id t k then some e else select h id t k := by
  cases hv : visibleAt e id t k <;> simp [select, List.reverse_append, List.find?, hv]

theorem late_observation (h : History) (e : Event) (id t k : Nat)
    (late : k < e.observedAt) :
    select (h ++ [e]) id t k = select h id t k := by
  rw [select_append]
  simp [visibleAt, Nat.not_le_of_gt late]

theorem future_effective (h : History) (e : Event) (id t k : Nat)
    (future : t < e.start) :
    select (h ++ [e]) id t k = select h id t k := by
  rw [select_append]
  simp [visibleAt, Nat.not_le_of_gt future]

theorem visible_replaces (h : History) (e : Event) (id t k : Nat)
    (ok : visibleAt e id t k = true) :
    select (h ++ [e]) id t k = some e := by
  rw [select_append]
  simp [ok]

theorem selected_visibleAt {h : History} {e : Event} {id t k : Nat}
    (ok : select h id t k = some e) :
    e.edge = id ∧ e.observedAt ≤ k ∧ e.start ≤ t := by
  have m := List.find?_some ok
  simpa [visibleAt, Bool.and_eq_true, and_assoc] using m

theorem no_fallback (h : History) (e : Event) (id t k : Nat)
    (ok : visibleAt e id t k = true) :
    rawView (h ++ [e]) id t k = reading e t := by
  simp [rawView, visible_replaces h e id t k ok]

theorem withdrawn_inactive (e : Event) (t : Nat) (w : e.status = .withdrawn) :
    reading e t = .inactive := by
  unfold reading
  split <;> simp [w]

theorem ancestry_not_control (e : Event) (t n : Nat) (a : e.key.kind = .ancestry) :
    reading e t ≠ .control n := by
  unfold reading
  split
  · simp
  · cases h : e.status <;> simp [a]

theorem contested_not_control (e : Event) (t n : Nat) (c : e.status = .contested) :
    reading e t ≠ .control n := by
  unfold reading
  split <;> simp [c]

theorem declared_not_control (e : Event) (t n : Nat) (c : e.status = .declared) :
    reading e t ≠ .control n := by
  unfold reading
  split <;> simp [c]

-- The witness bottleneck is no greater than any listed edge.
theorem min_le_edge {p : List Event} {n : Nat} (ok : pathMin p = some n)
    (e : Event) (mem : e ∈ p) : n ≤ e.strength := by
  induction p generalizing n with
  | nil => simp [pathMin] at ok
  | cons f fs ih =>
    simp only [pathMin] at ok
    cases z : pathMin fs with
    | none =>
      have empty : fs = [] := by
        cases fs <;> simp [pathMin] at z ⊢
      subst fs
      simp [pathMin] at ok mem
      subst e
      omega
    | some m =>
      simp [z] at ok
      rw [← ok]
      simp only [List.mem_cons] at mem
      rcases mem with rfl | mem
      · exact Nat.min_le_left _ _
      · exact Nat.le_trans (Nat.min_le_right _ _) (ih z mem)

theorem empty_path_refused (h : History) (t k s a f z : Nat) :
    pathBound h t k s a f z [] = none := by
  unfold pathBound
  split
  · rfl
  · split <;> rfl

theorem path_bound_le_edge {h : History} {p : List Event} {t k s a f z n : Nat}
    (ok : pathBound h t k s a f z p = some n) (e : Event) (mem : e ∈ p) :
    n ≤ e.strength := by
  unfold pathBound at ok
  split at ok
  · contradiction
  · split at ok
    · exact min_le_edge ok e mem
    · contradiction

theorem chain_positive {h : History} {t k s a f z : Nat} {seen : List Nat}
    {p : List Event} (ok : chain h t k s a f z seen p = true) :
    ∀ e ∈ p, 0 < e.strength := by
  induction p generalizing f seen with
  | nil => simp
  | cons e es ih =>
    simp only [chain, Bool.and_eq_true] at ok
    have hopOk := of_decide_eq_true ok.1
    intro x mem
    simp only [List.mem_cons] at mem
    rcases mem with rfl | mem
    · exact hopOk.2.2.2.2.2.2.1
    · exact ih ok.2 x mem

theorem min_positive {p : List Event} {n : Nat} (ok : pathMin p = some n)
    (pos : ∀ e ∈ p, 0 < e.strength) : 0 < n := by
  induction p generalizing n with
  | nil => simp [pathMin] at ok
  | cons e es ih =>
    have ep := pos e (by simp)
    simp only [pathMin] at ok
    cases z : pathMin es with
    | none => simp [z] at ok; omega
    | some m =>
      have mp := ih z (fun x hm => pos x (by simp [hm]))
      simp [z] at ok
      omega

theorem path_positive {h : History} {p : List Event} {t k s a f z n : Nat}
    (ok : pathBound h t k s a f z p = some n) : 0 < n := by
  unfold pathBound at ok
  split at ok
  · contradiction
  · rename_i l _
    split at ok
    · rename_i ch
      exact min_positive ok (chain_positive ch)
    · contradiction

theorem fold_none (tail : History) : tail.foldl step none = none := by
  induction tail with
  | nil => rfl
  | cons e es ih => exact ih

theorem fold_exact {tail pre out : History}
    (ok : tail.foldl step (some pre) = some out) : out = pre ++ tail := by
  induction tail generalizing pre with
  | nil => simp at ok; simp [ok]
  | cons e es ih =>
    simp only [List.foldl_cons, step] at ok
    change es.foldl step (admit pre e) = some out at ok
    cases a : admit pre e with
    | none => rw [a, fold_none] at ok; contradiction
    | some next =>
      rw [a] at ok
      rw [ih ok, admit_prefix a]
      simp

theorem replay_exact {h out : History} (ok : replay h = some out) : out = h := by
  have q := fold_exact ok
  simpa using q

theorem checked_late_observation {h : History} {e : Event} (id t k : Nat)
    (ok : replay h = some h) (admitted : acceptable h e = true)
    (late : k < e.observedAt) :
    view (h ++ [e]) id t k = view h id t k := by
  simp [view, replay_valid_append ok admitted, ok, rawView, late_observation h e id t k late]

theorem checked_future_effective {h : History} {e : Event} (id t k : Nat)
    (ok : replay h = some h) (admitted : acceptable h e = true)
    (future : t < e.start) :
    view (h ++ [e]) id t k = view h id t k := by
  simp [view, replay_valid_append ok admitted, ok, rawView, future_effective h e id t k future]

theorem chain_bound_evidence {h : History} {t k scope axis src dst : Nat} {seen : List Nat}
    {p : List Event} (ok : chain h t k scope axis src dst seen p = true) :
    ∀ e ∈ p, select h e.edge t k = some e ∧ e.key.scope = scope ∧ e.key.axis = axis ∧
      e.key.kind = .control ∧ reading e t = .control e.strength := by
  induction p generalizing src seen with
  | nil => simp
  | cons x xs ih =>
    simp only [chain, Bool.and_eq_true] at ok
    have hp := of_decide_eq_true ok.1
    rcases hp with ⟨sel, _, sc, ax, kd, rd, _, _⟩
    intro e mem
    simp only [List.mem_cons] at mem
    rcases mem with rfl | mem
    · exact ⟨sel, sc, ax, kd, rd⟩
    · exact ih ok.2 e mem

theorem path_evidence {h : History} {p : List Event} {t k s a f z n : Nat}
    (ok : pathBound h t k s a f z p = some n) :
    ∀ e ∈ p, select h e.edge t k = some e ∧ e.key.scope = s ∧ e.key.axis = a ∧
      e.key.kind = .control ∧ reading e t = .control e.strength := by
  unfold pathBound at ok
  split at ok
  · contradiction
  · rename_i l replayOk
    split at ok
    · rename_i ch
      rw [← replay_exact replayOk]
      exact chain_bound_evidence ch
    · contradiction

end CIP002
