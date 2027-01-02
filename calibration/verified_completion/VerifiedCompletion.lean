import Std

/- REPLIT-001. Each obligation is a required proof, not a test count.
   Only unresolved reports enter this model. Scope names are opaque IDs. -/
namespace VerifiedCompletion

inductive Status where
  | pass | fail | blocked | unrun
  deriving DecidableEq, Repr

structure Contract where
  head : Nat
  revision : Nat
  required : List Nat

structure Row where
  head : Nat
  revision : Nat
  checkId : Nat
  status : Status
  deriving DecidableEq

def matchesCheck (c : Contract) (p : Nat) (r : Row) : Bool :=
  r.head == c.head && r.revision == c.revision && r.checkId == p

def accepts (c : Contract) (rows : List Row) : Bool :=
  !c.required.isEmpty && c.required.all fun p =>
    let hits := rows.filter (matchesCheck c p)
    !hits.isEmpty && hits.all (fun r => r.status == .pass)

-- A relational specification independent of the filtering algorithm.
def Relevant (c : Contract) (r : Row) : Prop :=
  r.checkId ∈ c.required ∧ r.head = c.head ∧ r.revision = c.revision

def Covered (c : Contract) (rows : List Row) : Prop :=
  ∀ p ∈ c.required, ∃ r ∈ rows, r.head = c.head ∧
    r.revision = c.revision ∧ r.checkId = p ∧ r.status = .pass

def Clean (c : Contract) (rows : List Row) : Prop :=
  ∀ r ∈ rows, Relevant c r → r.status = .pass

theorem exact_check (c : Contract) (rows : List Row) :
    accepts c rows = true ↔ c.required ≠ [] ∧ Covered c rows ∧ Clean c rows := by
  simp only [accepts, Bool.and_eq_true, Bool.not_eq_true', List.isEmpty_eq_false_iff,
    List.all_eq_true, List.mem_filter, matchesCheck, beq_iff_eq]
  constructor
  · rintro ⟨ne, h⟩
    refine ⟨ne, ?_, ?_⟩
    · intro p hp
      obtain ⟨r, hr⟩ := List.exists_mem_of_ne_nil _ (h p hp).1
      simp only [List.mem_filter, matchesCheck, Bool.and_eq_true, beq_iff_eq] at hr
      exact ⟨r, hr.1, hr.2.1.1, hr.2.1.2, hr.2.2, (h p hp).2 r hr⟩
    · rintro r hr ⟨hp, hh, hv⟩
      exact (h r.checkId hp).2 r ⟨hr, ⟨hh, hv⟩, rfl⟩
  · rintro ⟨ne, covered, clean⟩
    refine ⟨ne, ?_⟩
    intro p hp
    obtain ⟨r, hr, hh, hv, hi, _⟩ := covered p hp
    constructor
    · apply List.ne_nil_of_mem (a := r)
      simp only [List.mem_filter, matchesCheck, Bool.and_eq_true, beq_iff_eq]
      exact ⟨hr, ⟨hh, hv⟩, hi⟩
    · rintro x ⟨hx, ⟨a, b⟩, e⟩
      exact clean x hx ⟨e.symm ▸ hp, a, b⟩

-- A passing report already has witnesses. Exactly which omissions can overturn it?
theorem extension_iff (c : Contract) (seen extra : List Row)
    (ok : accepts c seen = true) :
    accepts c (seen ++ extra) = true ↔ Clean c extra := by
  obtain ⟨ne, cov, clean⟩ := (exact_check c seen).mp ok
  rw [exact_check]
  constructor
  · intro h r hr
    exact h.2.2 r (List.mem_append_right seen hr)
  · intro more
    refine ⟨ne, ?_, ?_⟩
    · intro p hp
      obtain ⟨r, hr, e⟩ := cov p hp
      exact ⟨r, List.mem_append_left extra hr, e⟩
    · intro r hr
      rcases List.mem_append.mp hr with h | h
      · exact clean r h
      · exact more r h

-- Even a perfect local check cannot rule out an unreported current failure.
theorem hidden_failure (c : Contract) (seen : List Row) (p : Nat)
    (hp : p ∈ c.required) (ok : accepts c seen = true) :
    accepts c (seen ++ [⟨c.head, c.revision, p, .fail⟩]) ≠ true := by
  intro h
  have clean := (extension_iff _ _ _ ok).mp h
  have bad := clean ⟨c.head, c.revision, p, .fail⟩ (by simp) ⟨hp, rfl, rfl⟩
  contradiction

def target : Contract := ⟨1, 1, [1, 2]⟩
def good : List Row := [⟨1, 1, 1, .pass⟩, ⟨1, 1, 2, .pass⟩]
def twice : List Row := [⟨1, 1, 1, .pass⟩, ⟨1, 1, 1, .pass⟩]

-- Even the entire ordered status list at the right scope loses the proof IDs.
theorem statuses_insufficient :
    ¬ ∃ f : List Status → Bool, ∀ rs, f (rs.map Row.status) = accepts target rs := by
  rintro ⟨f, hf⟩
  have a : f [.pass, .pass] = true := hf good
  have b : f [.pass, .pass] = false := hf twice
  exact Bool.noConfusion (a.symm.trans b)

-- Shared enumeration order for the optional Python differential check.
def alphabet : List Row :=
  [1, 2].flatMap (fun p => [Status.pass, .fail, .blocked, .unrun].map
    (fun s => (⟨1, 1, p, s⟩ : Row))) ++
  [(0, 1, 2), (1, 0, 2), (1, 1, 3)].flatMap (fun (h, v, p) =>
    [Status.pass, .fail].map fun s => (⟨h, v, p, s⟩ : Row))

def reports : Nat → List (List Row)
  | 0 => [[]]
  | n + 1 => alphabet.flatMap fun r => (reports n).map (r :: ·)

end VerifiedCompletion

open VerifiedCompletion

def main : IO Unit := do
  for n in [:4] do
    IO.println (String.mk ((reports n).map fun rs => if accepts target rs then '1' else '0'))
