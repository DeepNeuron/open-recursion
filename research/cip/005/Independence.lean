/- provenance: author=chatgpt; model=gpt-6.2; date=2026-12-27; limitation_origin=unknown -/
import Std
namespace CIP005
structure Request where
  subject : Nat
  proposer : Nat
  scope : Nat
  roots : List Nat
  coverage : Bool
  mandate : Bool
  deriving DecidableEq, Repr
structure Candidate where
  id : Nat
  scope : Nat
  human : Bool
  authorized : Bool
  coverage : Bool
  material : Bool
  unresolved : Bool
  roots : List Nat
  deriving DecidableEq, Repr
def roots (c : Candidate) := c.id :: c.roots
def subjectRoots (r : Request) := r.subject :: r.proposer :: r.roots
def disjoint (a b : List Nat) : Bool :=
  a.all (fun x => !b.contains x)
def eligible (r : Request) (c : Candidate) : Bool :=
  decide (c.id ≠ r.subject ∧ c.id ≠ r.proposer ∧ c.scope = r.scope) &&
  c.human && c.authorized && c.coverage && !c.material && !c.unresolved &&
  disjoint (roots c) (subjectRoots r)
def separate : List Candidate → Bool
  | [] => true
  | a :: rest => rest.all (fun b => disjoint (roots a) (roots b)) && separate rest
def panel (r : Request) (cs : List Candidate) : Bool :=
  r.coverage && r.mandate && decide (2 ≤ cs.length) &&
  decide ((cs.map Candidate.id).Nodup) && cs.all (eligible r) && separate cs

theorem panel_requirements (r : Request) (cs : List Candidate) (h : panel r cs = true) :
    r.coverage = true ∧ r.mandate = true ∧ 2 ≤ cs.length ∧
    (cs.map Candidate.id).Nodup ∧ cs.all (eligible r) = true ∧ separate cs = true := by
  simp [panel] at h
  exact ⟨h.1.1.1.1.1, h.1.1.1.1.2, h.1.1.1.2, h.1.1.2, List.all_eq_true.mpr h.1.2, h.2⟩

theorem candidate_required (r : Request) (cs : List Candidate) (c : Candidate)
    (h : panel r cs = true) (mem : c ∈ cs) : eligible r c = true :=
  List.all_eq_true.mp (panel_requirements r cs h).2.2.2.2.1 c mem

theorem eligible_requirements (r : Request) (c : Candidate) (h : eligible r c = true) :
    c.id ≠ r.subject ∧ c.id ≠ r.proposer ∧ c.scope = r.scope ∧
    c.human = true ∧ c.authorized = true ∧ c.coverage = true ∧ c.material = false ∧
    c.unresolved = false ∧ disjoint (roots c) (subjectRoots r) = true := by
  simp [eligible] at h
  rcases h with ⟨⟨⟨⟨⟨⟨⟨sub, prop, scope⟩, human⟩, auth⟩, cov⟩, mat⟩, unc⟩, dis⟩
  exact ⟨sub, prop, scope, human, auth, cov, mat, unc, dis⟩

theorem disjoint_no_shared_root (a b : List Nat) (h : disjoint a b = true) (i : Nat)
    (ha : i ∈ a) : i ∉ b := by
  have hh := List.all_eq_true.mp h i ha
  simpa using hh

theorem separate_pairwise (cs : List Candidate) (h : separate cs = true) :
    cs.Pairwise (fun a b => ∀ i ∈ roots a, i ∉ roots b) := by
  induction cs with
  | nil => exact List.Pairwise.nil
  | cons a rest ih =>
    simp [separate] at h
    apply List.Pairwise.cons
    · intro b mem i hi
      exact disjoint_no_shared_root _ _ (h.1 b mem) i hi
    · exact ih h.2

theorem panel_no_shared_roots (r : Request) (cs : List Candidate) (h : panel r cs = true) :
    cs.Pairwise (fun a b => ∀ i ∈ roots a, i ∉ roots b) :=
  separate_pairwise cs (panel_requirements r cs h).2.2.2.2.2

theorem panel_no_self_review (r : Request) (cs : List Candidate) (h : panel r cs = true)
    (c : Candidate) (mem : c ∈ cs) : c.id ≠ r.subject ∧ c.id ≠ r.proposer := by
  have x := eligible_requirements r c (candidate_required r cs c h mem)
  exact ⟨x.1, x.2.1⟩
end CIP005
