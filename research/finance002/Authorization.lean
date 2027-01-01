/- FINANCE-002. A serialized, synthetic one-use consent policy. -/

namespace Finance002

abbrev Terms := Nat
structure Receipt where
  terms : Terms
  revision : Nat
  deriving DecidableEq, Repr

structure State where
  revision : Nat := 0
  preview : Option Terms := none
  approved : Option Receipt := none
  deriving DecidableEq, Repr

inductive Event where
  | preview (t : Terms)
  | confirm (r : Receipt)
  | revoke | lapse | read
  | consume (t : Terms)
  deriving Repr

def bound (s : State) (r : Receipt) : Bool :=
  decide (s.preview = some r.terms ∧ r.revision = s.revision)

def permits (s : State) (t : Terms) : Bool :=
  decide (s.preview = some t ∧ s.approved = some ⟨t, s.revision⟩)

def clear (s : State) : State := { revision := s.revision + 1 }

def step (s : State) : Event → State
  | .preview t => { revision := s.revision + 1, preview := some t }
  | .confirm r => if bound s r then { s with approved := some r } else s
  | .revoke | .lapse => clear s
  | .read => s
  | .consume t => if permits s t then clear s else s

def run (s : State) (es : List Event) : State := es.foldl step s

theorem monotone (s : State) (e : Event) : s.revision ≤ (step s e).revision := by
  cases e <;> simp [step, clear] <;> split <;> simp

theorem run_monotone (s : State) (es : List Event) :
    s.revision ≤ (run s es).revision := by
  induction es generalizing s with
  | nil => exact Nat.le_refl _
  | cons e tail ih => exact Nat.le_trans (monotone s e) (ih (step s e))

-- Even after arbitrary later events, replaying this receipt cannot change state.
theorem stale_inert (s : State) (r : Receipt) (es : List Event)
    (h : r.revision < s.revision) :
    step (run s es) (.confirm r) = run s es := by
  have ne := Nat.ne_of_lt (Nat.lt_of_lt_of_le h (run_monotone s es))
  simp [step, bound, ne]

theorem revoke_permanent (s : State) (r : Receipt) (es : List Event)
    (h : r.revision = s.revision) :
    let later := run (step s .revoke) es
    step later (.confirm r) = later := by
  apply stale_inert
  simp [step, clear, h]

theorem consumes_once (s : State) (t : Terms) (h : permits s t = true) :
    let next := step s (.consume t)
    (∀ u, permits next u = false) ∧
    (∀ es, step (run next es) (.confirm ⟨t, s.revision⟩) = run next es) := by
  simp only [step, h, if_true]
  constructor
  · intro u; simp [permits, clear]
  · intro es; apply stale_inert; simp [clear]

-- Without a fresh confirmation, no sequence of other events can restore consent.
def noConfirm : Event → Prop
  | .confirm _ => False
  | _ => True

theorem stays_empty (s : State) (es : List Event)
    (empty : s.approved = none) (h : ∀ e ∈ es, noConfirm e) :
    (run s es).approved = none := by
  induction es generalizing s with
  | nil => exact empty
  | cons e es ih =>
    have ok := h e (by simp)
    apply ih (step s e)
    · cases e <;> simp_all [noConfirm, step, clear, permits]
    · exact fun a ha => h a (List.mem_cons_of_mem _ ha)

theorem fresh_works (s : State) (t u : Terms) :
    permits (run s [.preview t, .confirm ⟨t, s.revision + 1⟩]) u = true ↔ t = u := by
  simp [run, step, bound, permits]

-- A complete and sound decision from an observation exists exactly when
-- authorizability is constant on each fibre of that observation.
theorem identifiable {X Y : Type} (view : X → Y) (allowed : X → Prop) :
    (∃ rule : Y → Prop, ∀ x, rule (view x) ↔ allowed x) ↔
    (∀ a b, view a = view b → (allowed a ↔ allowed b)) := by
  constructor
  · rintro ⟨rule, ok⟩ a b eq
    rw [← ok a, ← ok b, eq]
  · intro h
    refine ⟨fun y => ∃ x, view x = y ∧ allowed x, ?_⟩
    intro x
    constructor
    · rintro ⟨a, eq, yes⟩
      exact (h a x eq).mp yes
    · exact fun yes => ⟨x, rfl, yes⟩

-- Both histories end at the same preview and revision. Only one has fresh consent.
def restored := run {} [.preview 0, .confirm ⟨0,1⟩, .preview 1, .preview 0]
def renewed := step restored (.confirm ⟨0,3⟩)

theorem snapshot_insufficient :
    ¬ ∃ rule : (Option Terms × Nat) → Prop, ∀ s : State,
        rule (s.preview, s.revision) ↔ permits s 0 = true := by
  rintro ⟨rule, ok⟩
  have yes := (ok renewed).mpr (by decide)
  have bad := (ok restored).mp yes
  exact absurd bad (by decide)

end Finance002

#print axioms Finance002.stale_inert
#print axioms Finance002.revoke_permanent
#print axioms Finance002.consumes_once
#print axioms Finance002.stays_empty
#print axioms Finance002.fresh_works
#print axioms Finance002.identifiable
#print axioms Finance002.snapshot_insufficient
