/- provenance: author=chatgpt; model=gpt-6.2; date=2026-12-27; limitation_origin=unknown -/
import Std
namespace CIP003
structure Obligation where
  origin : Nat
  holder : Nat
  scope : Nat
  original : Nat
  remaining : Nat
  due : Nat
  revision : Nat
  deriving DecidableEq, Repr
structure Certificate where
  finding : Nat
  revision : Nat
  holder : Nat
  scope : Nat
  destination : Nat
  tag : Nat
  units : Nat
  reviewer : Nat
  evidence : Nat
  independent : Bool
  authorized : Bool
  accepted : Bool
  deriving DecidableEq, Repr
inductive Action where
  | openFinding (holder scope units due : Nat)
  | audit (revision : Nat)
  | transfer (revision next : Nat) (cert : Certificate)
  | remediate (revision units : Nat) (cert : Certificate)
  deriving DecidableEq, Repr
structure Event where
  id : Nat
  observed : Nat
  action : Action
  deriving DecidableEq, Repr
def checkCert (i : Nat) (o : Obligation) (tag units dest : Nat) (c : Certificate) (used : List Nat) : Bool :=
  decide (c.finding = i ∧ c.revision = o.revision ∧ c.holder = o.holder ∧
    c.scope = o.scope ∧ c.destination = dest ∧ c.tag = tag ∧ c.units = units ∧
    c.reviewer ≠ o.origin ∧ c.reviewer ≠ o.holder ∧ c.reviewer ≠ dest ∧
    c.evidence ≠ 0 ∧ c.evidence ∉ used ∧ c.independent = true ∧
    c.authorized = true ∧ c.accepted = true)
def advance (i : Nat) (old : Option Obligation) (a : Action) (used : List Nat) : Option Obligation :=
  match old, a with
  | none, .openFinding holder scope units due =>
    if 0 < units then some ⟨holder, holder, scope, units, units, due, 0⟩ else none
  | some o, .audit r =>
    if r = o.revision then some {o with revision := r + 1} else none
  | some o, .transfer r dest c =>
    if r = o.revision ∧ dest ≠ o.holder ∧ checkCert i o 1 0 dest c used = true then
      some {o with holder := dest, revision := r + 1} else none
  | some o, .remediate r units c =>
    if r = o.revision ∧ 0 < units ∧ units ≤ o.remaining ∧ checkCert i o 2 units o.holder c used = true then
      some {o with remaining := o.remaining - units, revision := r + 1} else none
  | _, _ => none
structure State where
  entries : Nat → Option Obligation
  known : List Nat
  used : List Nat
  watermark : Nat
def empty : State := ⟨fun _ => none, [], [], 0⟩
def evidenceOf : Action → Option Nat
  | .transfer _ _ c | .remediate _ _ c => some c.evidence
  | _ => none
def record (s : State) (e : Event) (o : Obligation) : State :=
  ⟨fun j => if j = e.id then some o else s.entries j,
   if e.id ∈ s.known then s.known else e.id :: s.known,
   match evidenceOf e.action with | none => s.used | some x => x :: s.used,
   e.observed⟩
def step (s : State) (e : Event) : Option State :=
  if e.observed < s.watermark then none
  else (advance e.id (s.entries e.id) e.action s.used).map (record s e)
def replay (h : List Event) : Option State :=
  h.foldl (fun s e => s.bind (fun x => step x e)) (some empty)
def stateAt (h : List Event) (k : Nat) : Option State :=
  match replay h with
  | none => none
  | some _ => replay (h.filter (fun e => e.observed ≤ k))
def view (h : List Event) (k i : Nat) : Option (Option Obligation) :=
  (stateAt h k).map (fun s => s.entries i)
def overdue (h : List Event) (k i : Nat) : Option Bool :=
  (view h k i).bind (fun o => o.map (fun x => decide (x.due ≤ k ∧ 0 < x.remaining)))
def hasDebt (s : State) (holder scope : Nat) : Bool :=
  s.known.any (fun i => match s.entries i with
    | none => false
    | some o => decide (o.holder = holder ∧ o.scope = scope ∧ 0 < o.remaining))
structure Request where
  holder : Nat
  scope : Nat
  coverage : Bool
  mandate : Bool
  essential : Bool
  narrow : Bool
  timeBound : Bool
  oversight : Bool
  deriving DecidableEq, Repr
inductive Route where
  | ordinaryReview | continuityReview | withheld
  deriving DecidableEq, Repr
def ordinary (h : List Event) (k : Nat) (r : Request) : Bool :=
  match stateAt h k with
  | none => false
  | some s => r.coverage && r.mandate && !hasDebt s r.holder r.scope
def continuity (r : Request) : Bool :=
  r.mandate && r.essential && r.narrow && r.timeBound && r.oversight
def route (h : List Event) (k : Nat) (r : Request) : Route :=
  if ordinary h k r then .ordinaryReview
  else if continuity r then .continuityReview else .withheld

def core (o : Obligation) := (o.origin, o.scope, o.original, o.due)

theorem existing_core (i : Nat) (o n : Obligation) (a : Action) (u : List Nat)
    (ok : advance i (some o) a u = some n) : core n = core o ∧ n.remaining ≤ o.remaining := by
  cases a <;> simp [advance] at ok
  all_goals obtain ⟨_, rfl⟩ := ok; simp [core]

theorem audit_preserves (i : Nat) (o n : Obligation) (r : Nat) (u : List Nat)
    (ok : advance i (some o) (.audit r) u = some n) : n.remaining = o.remaining := by
  simp [advance] at ok
  obtain ⟨_, rfl⟩ := ok; simp

theorem transfer_preserves (i : Nat) (o n : Obligation) (r d : Nat) (c : Certificate) (u : List Nat)
    (ok : advance i (some o) (.transfer r d c) u = some n) : n.remaining = o.remaining ∧ n.holder = d := by
  simp [advance] at ok
  obtain ⟨_, rfl⟩ := ok; simp

theorem remediation_exact (i : Nat) (o n : Obligation) (r q : Nat) (c : Certificate) (u : List Nat)
    (ok : advance i (some o) (.remediate r q c) u = some n) :
    0 < q ∧ q ≤ o.remaining ∧ n.remaining = o.remaining - q ∧ n.holder = o.holder :=
  by simp [advance] at ok; obtain ⟨conditions, rfl⟩ := ok; simp_all

theorem only_remediation_decreases (i : Nat) (o n : Obligation) (a : Action) (u : List Nat)
    (ok : advance i (some o) a u = some n) (lt : n.remaining < o.remaining) :
    ∃ r q c, a = .remediate r q c := by
  cases a with
  | openFinding => simp [advance] at ok
  | audit r => have := audit_preserves i o n r u ok; omega
  | transfer r d c => have := (transfer_preserves i o n r d c u ok).1; omega
  | remediate r q c => exact ⟨r,q,c,rfl⟩

theorem zero_stays_zero (i : Nat) (o n : Obligation) (a : Action) (u : List Nat)
    (ok : advance i (some o) a u = some n) (z : o.remaining = 0) : n.remaining = 0 := by
  have := (existing_core i o n a u ok).2
  omega

theorem open_bound (i : Nat) (n : Obligation) (a : Action) (u : List Nat)
    (ok : advance i none a u = some n) : n.remaining = n.original := by
  cases a <;> simp [advance] at ok
  obtain ⟨_, rfl⟩ := ok; rfl

theorem step_record (s t : State) (e : Event) (ok : step s e = some t) :
    ∃ o, advance e.id (s.entries e.id) e.action s.used = some o ∧ t = record s e o := by
  unfold step at ok
  split at ok
  · contradiction
  · cases h : advance e.id (s.entries e.id) e.action s.used <;> simp [h] at ok
    exact ⟨_, rfl, ok.symm⟩

theorem unrelated_unchanged (s t : State) (e : Event) (i : Nat)
    (ok : step s e = some t) (different : i ≠ e.id) : t.entries i = s.entries i := by
  obtain ⟨o, _, rfl⟩ := step_record s t e ok
  simp [record, different]

theorem step_bound (s t : State) (e : Event) (ok : step s e = some t)
    (bound : ∀ i o, s.entries i = some o → o.remaining ≤ o.original) :
    ∀ i o, t.entries i = some o → o.remaining ≤ o.original := by
  obtain ⟨n, adv, rfl⟩ := step_record s t e ok
  intro i o target
  by_cases eq : i = e.id
  · subst i
    simp [record] at target
    subst o
    cases old : s.entries e.id with
    | none => rw [old] at adv; exact Nat.le_of_eq (open_bound e.id n e.action s.used adv)
    | some p =>
      rw [old] at adv
      have inv := existing_core e.id p n e.action s.used adv
      have b := bound e.id p old
      have same : n.original = p.original := by simpa [core] using congrArg (fun x => x.2.2.1) inv.1
      omega
  · simp [record, eq] at target
    exact bound i o target

theorem replay_append (h : List Event) (e : Event) :
    replay (h ++ [e]) = (replay h).bind (fun s => step s e) := by
  simp [replay, List.foldl_append]

theorem fold_bound (h : List Event) (start : Option State) (s : State)
    (ok : h.foldl (fun st e => st.bind (fun x => step x e)) start = some s)
    (bound : ∀ t, start = some t → ∀ i o, t.entries i = some o → o.remaining ≤ o.original) :
    ∀ i o, s.entries i = some o → o.remaining ≤ o.original := by
  induction h generalizing start with
  | nil => simp at ok; exact bound s ok
  | cons e h ih =>
    apply ih _ ok
    intro t ht
    cases ps : start with
    | none => simp [ps] at ht
    | some st =>
      simp [ps] at ht
      exact step_bound st t e ht (bound st ps)

theorem replay_bound (h : List Event) (s : State) (ok : replay h = some s) :
    ∀ i o, s.entries i = some o → o.remaining ≤ o.original := by
  apply fold_bound h (some empty) s ok
  intro t ht
  simp at ht
  subst t
  simp [empty]

theorem late_view (h : List Event) (e : Event) (k i : Nat)
    (pre : (replay h).isSome = true) (post : (replay (h ++ [e])).isSome = true)
    (later : k < e.observed) : view (h ++ [e]) k i = view h k i := by
  cases p : replay h <;> cases q : replay (h ++ [e]) <;>
    simp_all [view, stateAt, List.filter_append, Nat.not_le_of_gt later]

theorem ordinary_requirements (h : List Event) (k : Nat) (r : Request)
    (ok : route h k r = .ordinaryReview) :
    ∃ s, stateAt h k = some s ∧ r.coverage = true ∧ r.mandate = true ∧ hasDebt s r.holder r.scope = false := by
  unfold route at ok
  split at ok
  · rename_i yes
    cases v : stateAt h k <;> simp [ordinary, v] at yes
    exact ⟨_, rfl, yes.1.1, yes.1.2, yes.2⟩
  · split at ok <;> contradiction

theorem continuity_requirements (h : List Event) (k : Nat) (r : Request)
    (ok : route h k r = .continuityReview) :
    r.mandate = true ∧ r.essential = true ∧ r.narrow = true ∧ r.timeBound = true ∧ r.oversight = true := by
  unfold route at ok
  split at ok
  · contradiction
  · split at ok
    · rename_i yes
      simp [continuity] at yes
      exact ⟨yes.1.1.1.1, yes.1.1.1.2, yes.1.1.2, yes.1.2, yes.2⟩
    · contradiction
theorem step_existing (s t : State) (e : Event) (i : Nat) (o : Obligation)
    (ok : step s e = some t) (old : s.entries i = some o) :
    ∃ n, t.entries i = some n ∧ core n = core o ∧ n.remaining ≤ o.remaining := by
  obtain ⟨n, adv, rfl⟩ := step_record s t e ok
  by_cases eq : i = e.id
  · subst i
    rw [old] at adv
    exact ⟨n, by simp [record], existing_core e.id o n e.action s.used adv⟩
  · exact ⟨o, by simp [record, eq, old]⟩

theorem fold_existing (h : List Event) (s t : State) (i : Nat) (o : Obligation)
    (ok : h.foldl (fun st e => st.bind (fun x => step x e)) (some s) = some t)
    (old : s.entries i = some o) :
    ∃ n, t.entries i = some n ∧ core n = core o ∧ n.remaining ≤ o.remaining := by
  induction h generalizing s o with
  | nil =>
    simp at ok
    subst t
    exact ⟨o, old, rfl, Nat.le_refl _⟩
  | cons e h ih =>
    simp only [List.foldl_cons] at ok
    change h.foldl (fun st ev => st.bind (fun x => step x ev)) (step s e) = some t at ok
    cases se : step s e with
    | none =>
      have impossible : ∀ l : List Event,
          l.foldl (fun st ev => st.bind (fun x => step x ev)) none = none := by
        intro l
        induction l with
        | nil => rfl
        | cons ev l hyp => exact hyp
      rw [se, impossible] at ok
      contradiction
    | some u =>
      rw [se] at ok
      obtain ⟨n, hn, hc, hb⟩ := step_existing s u e i o se old
      obtain ⟨m, hm, mc, mb⟩ := ih u n ok hn
      exact ⟨m, hm, mc.trans hc, Nat.le_trans mb hb⟩

theorem replay_existing (h tail : List Event) (s t : State) (i : Nat) (o : Obligation)
    (pre : replay h = some s) (post : replay (h ++ tail) = some t)
    (old : s.entries i = some o) :
    ∃ n, t.entries i = some n ∧ core n = core o ∧ n.remaining ≤ o.remaining := by
  simp only [replay, List.foldl_append] at post
  change tail.foldl (fun st e => st.bind (fun x => step x e)) (replay h) = some t at post
  rw [pre] at post
  exact fold_existing tail s t i o post old

theorem fresh_certificate (i : Nat) (o n : Obligation) (a : Action) (u : List Nat)
    (ok : advance i (some o) a u = some n) (x : Nat)
    (ev : evidenceOf a = some x) : x ∉ u := by
  cases a with
  | openFinding => simp [evidenceOf] at ev
  | audit => simp [evidenceOf] at ev
  | transfer r d c =>
    simp [advance] at ok
    simp [evidenceOf] at ev
    subst x
    have check := ok.1.2.2
    simp [checkCert] at check
    exact check.2.2.2.2.2.2.2.2.2.2.2.1
  | remediate r q c =>
    simp [advance] at ok
    simp [evidenceOf] at ev
    subst x
    have check := ok.1.2.2.2
    simp [checkCert] at check
    exact check.2.2.2.2.2.2.2.2.2.2.1

theorem step_evidence_nodup (s t : State) (e : Event) (ok : step s e = some t)
    (nd : s.used.Nodup) : t.used.Nodup := by
  obtain ⟨n, adv, rfl⟩ := step_record s t e ok
  cases ev : evidenceOf e.action with
  | none => simpa [record, ev] using nd
  | some x =>
    have fresh : x ∉ s.used := by
      cases old : s.entries e.id with
      | none =>
        rw [old] at adv
        cases act : e.action <;> simp [act, evidenceOf, advance] at ev adv
      | some o =>
        rw [old] at adv
        exact fresh_certificate e.id o n e.action s.used adv x ev
    simp [record, ev, fresh, nd]

theorem fold_evidence_nodup (h : List Event) (start : Option State) (s : State)
    (ok : h.foldl (fun st e => st.bind (fun x => step x e)) start = some s)
    (nd : ∀ t, start = some t → t.used.Nodup) : s.used.Nodup := by
  induction h generalizing start with
  | nil => exact nd s ok
  | cons e h ih =>
    apply ih _ ok
    intro t ht
    cases ps : start with
    | none => simp [ps] at ht
    | some st =>
      simp [ps] at ht
      exact step_evidence_nodup st t e ht (nd st ps)

theorem replay_evidence_nodup (h : List Event) (s : State) (ok : replay h = some s) : s.used.Nodup := by
  apply fold_evidence_nodup h (some empty) s ok
  intro t ht
  simp at ht
  subst t
  simp [empty]

theorem step_known (s t : State) (e : Event) (ok : step s e = some t)
    (known : ∀ i o, s.entries i = some o → i ∈ s.known) :
    ∀ i o, t.entries i = some o → i ∈ t.known := by
  obtain ⟨n, _, rfl⟩ := step_record s t e ok
  intro i o found
  by_cases eq : i = e.id
  · subst i
    simp [record]
    split <;> simp_all
  · simp [record, eq] at found
    have hk := known i o found
    simp [record]
    split <;> simp_all

theorem fold_known (h : List Event) (start : Option State) (s : State)
    (ok : h.foldl (fun st e => st.bind (fun x => step x e)) start = some s)
    (known : ∀ t, start = some t → ∀ i o, t.entries i = some o → i ∈ t.known) :
    ∀ i o, s.entries i = some o → i ∈ s.known := by
  induction h generalizing start with
  | nil => exact known s ok
  | cons e h ih =>
    apply ih _ ok
    intro t ht
    cases ps : start with
    | none => simp [ps] at ht
    | some st =>
      simp [ps] at ht
      exact step_known st t e ht (known st ps)

theorem replay_known (h : List Event) (s : State) (ok : replay h = some s) :
    ∀ i o, s.entries i = some o → i ∈ s.known := by
  apply fold_known h (some empty) s ok
  intro t ht
  simp at ht
  subst t
  simp [empty]

theorem ordinary_no_outstanding (h : List Event) (k i : Nat) (r : Request) (o : Obligation)
    (ok : route h k r = .ordinaryReview) (v : view h k i = some (some o))
    (holder : o.holder = r.holder) (scope : o.scope = r.scope) :
    o.remaining = 0 := by
  obtain ⟨s, hs, _, _, noDebt⟩ := ordinary_requirements h k r ok
  have entry : s.entries i = some o := by simpa [view, hs] using v
  have rp : replay (h.filter (fun e => e.observed ≤ k)) = some s := by
    cases rr : replay h <;> simp_all [stateAt]
  have member := replay_known _ s rp i o entry
  have noMatch := List.any_eq_false.mp noDebt
  have f := noMatch i member
  simp [entry, holder, scope] at f
  omega

end CIP003


