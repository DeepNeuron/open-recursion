/- provenance: author=chatgpt; model=gpt-6.2; date=2026-12-27; limitation_origin=unknown -/
import Std
namespace CIP004
inductive Axis where
  | financial | appointment | infrastructure | agenda | intellectual | other
  deriving DecidableEq, Repr
inductive Grade where
  | material | unresolved | bounded
  deriving DecidableEq, Repr
structure Link where
  controller : Nat
  dependent : Nat
  scope : Nat
  axis : Axis
  grade : Grade
  deriving DecidableEq, Repr
inductive Assessment where
  | materialExposure | unresolved | noRecordedMaterialWitness
  deriving DecidableEq, Repr
def edge (g : List Link) (s x y : Nat) : Bool :=
  g.any (fun e => decide (e.scope = s ∧ e.controller = x ∧ e.dependent = y ∧ e.grade = .material))
def chain (g : List Link) (s : Nat) : List Nat → Bool
  | x :: y :: xs => edge g s x y && chain g s (y :: xs)
  | _ => true
def path (g : List Link) (s x y : Nat) (p : List Nat) : Bool :=
  decide (x ≠ y ∧ p.head? = some x ∧ p.getLast? = some y ∧ 2 ≤ p.length) && chain g s p
def hasWitness (g : List Link) (s x y : Nat) (ps : List (List Nat)) : Bool :=
  ps.any (path g s x y)
def unresolved (g : List Link) (s : Nat) : Bool :=
  g.any (fun e => decide (e.scope = s ∧ e.grade = .unresolved))
def assess (g : List Link) (s x y : Nat) (ps : List (List Nat)) (coverage : Bool) : Assessment :=
  if hasWitness g s x y ps then .materialExposure
  else if !coverage || unresolved g s then .unresolved
  else .noRecordedMaterialWitness

theorem exposure_witness (g : List Link) (s x y : Nat) (ps : List (List Nat)) (c : Bool)
    (h : assess g s x y ps c = .materialExposure) : ∃ p ∈ ps, path g s x y p = true := by
  unfold assess at h
  split at h
  · rename_i yes
    exact List.any_eq_true.mp yes
  · split at h <;> contradiction

theorem witness_suffices (g : List Link) (s x y : Nat) (ps : List (List Nat)) (c : Bool)
    (h : hasWitness g s x y ps = true) : assess g s x y ps c = .materialExposure := by
  simp [assess, h]

theorem append_preserves_exposure (g : List Link) (s x y : Nat) (ps more : List (List Nat)) (c d : Bool)
    (h : assess g s x y ps c = .materialExposure) :
    assess g s x y (ps ++ more) d = .materialExposure := by
  obtain ⟨p, pm, hp⟩ := exposure_witness g s x y ps c h
  apply witness_suffices
  apply List.any_eq_true.mpr
  exact ⟨p, List.mem_append_left more pm, hp⟩

theorem no_witness_conditions (g : List Link) (s x y : Nat) (ps : List (List Nat)) (c : Bool)
    (h : assess g s x y ps c = .noRecordedMaterialWitness) :
    c = true ∧ unresolved g s = false ∧ hasWitness g s x y ps = false := by
  unfold assess at h
  split at h
  · contradiction
  · rename_i no
    split at h
    · contradiction
    · rename_i clear
      simp at clear no
      exact ⟨clear.1, clear.2, no⟩

theorem path_endpoints (g : List Link) (s x y : Nat) (p : List Nat)
    (h : path g s x y p = true) :
    x ≠ y ∧ p.head? = some x ∧ p.getLast? = some y ∧ 2 ≤ p.length ∧ chain g s p = true := by
  simp [path] at h
  exact ⟨h.1.1, h.1.2.1, h.1.2.2.1, h.1.2.2.2, h.2⟩

theorem no_coverage_not_clear (g : List Link) (s x y : Nat) (ps : List (List Nat)) :
    assess g s x y ps false ≠ .noRecordedMaterialWitness := by
  intro h
  have := (no_witness_conditions g s x y ps false h).1
  contradiction
end CIP004
