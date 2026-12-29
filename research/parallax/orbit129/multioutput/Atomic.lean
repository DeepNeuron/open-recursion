import Std

namespace MultiCut

variable {V : Type} (E : V → V → Prop) (R : V → Prop)

/-- Reach the exterior from some output, staying outside after the first hop. -/
inductive After : V → Prop where
  | start {u v} : R u → E u v → ¬ R v → After v
  | next {u v} : After u → E u v → ¬ R v → After v

def Returns := ∃ u v, After E R u ∧ E u v ∧ R v

/-- All outputs become available at the same step. Only internal edges disappear. -/
def Atomic := ∃ (t : V → Nat) (block : Nat),
  (∀ x, R x → t x = block) ∧
  ∀ u v, E u v → ¬ (R u ∧ R v) → t u < t v

theorem noReturn (h : Atomic E R) : ¬ Returns E R := by
  obtain ⟨t, block, inside, step⟩ := h
  have later : ∀ u, After E R u → ¬ R u ∧ block < t u := by
    intro u path
    induction path with
    | start hu e hv =>
      exact ⟨hv, (inside _ hu) ▸ step _ _ e (fun both => hv both.2)⟩
    | next _ e hv ih =>
      exact ⟨hv, Nat.lt_trans ih.2 (step _ _ e (fun both => hv both.2))⟩
  rintro ⟨u, v, path, edge, hv⟩
  have hu := later u path
  have contra := Nat.lt_trans hu.2 (step _ _ edge (fun both => hu.1 both.1))
  rw [inside v hv] at contra
  exact Nat.lt_irrefl _ contra

/-- Given a bounded topological order, put unrelated exterior vertices
    before the block and all descendants after it, preserving each order. -/
theorem atomic_iff (rank : V → Nat) (bound : Nat)
    (bounded : ∀ v, rank v < bound) (dag : ∀ u v, E u v → rank u < rank v) :
    Atomic E R ↔ ¬ Returns E R := by
  classical
  refine ⟨noReturn E R, fun no => ?_⟩
  let t := fun x => if R x then bound else
    if After E R x then bound + 1 + rank x else rank x
  refine ⟨t, bound, fun x hx => by simp [t, hx], ?_⟩
  intro u v e crossing
  have lt := dag u v e
  have ub := bounded u
  by_cases hu : R u
  · have hv : ¬ R v := fun h => crossing ⟨hu, h⟩
    have path := After.start (E := E) (R := R) hu e hv
    simp [t, hu, hv, path]
    omega
  by_cases path : After E R u
  · have hv : ¬ R v := fun h => no ⟨u, v, path, e, h⟩
    have nextPath := After.next path e hv
    simp [t, hu, hv, path, nextPath, lt]
  · simp only [t, if_neg hu, if_neg path]
    split <;> first | omega | split <;> omega

end MultiCut
