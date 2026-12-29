import Concept

namespace PathExample
open Concept
-- The compatibility path A--C--D--B. Three answers encoded as 0,1,2.
def ok (i : Fin 4) (a : Fin 3) : Prop :=
  a.val = i.val % 2 ∨ (i.val ≥ 2 ∧ a = 2)
def side (i : Fin 4) : Fin 3 := ⟨i.val % 2,by omega⟩
def bridge (i : Fin 4) : Fin 3 := if i.val ≥ 2 then 2 else side i

theorem side_sound : Sound ok side := fun _ => Or.inl rfl

theorem bridge_sound : Sound ok bridge := by
  unfold Sound ok bridge side
  decide

theorem no_one_label : ¬ Fits ok (fun _ => ()) := by
  rintro ⟨d,h⟩
  have x : ok 0 (d ()) := h 0
  have y : ok 1 (d ()) := h 1
  simp [ok] at x y
  omega

/-- 0 and 1 force distinct outputs. Every sound rule with at most
    two outputs is therefore side, up to names of representation labels. -/
theorem only_two (f : Fin 4 → Fin 3) (h : Sound ok f)
    (two : ∀ i, f i = f 0 ∨ f i = f 1) : f = side := by
  have x := h 0
  have y := h 1
  simp [ok] at x y
  funext i
  have q := h i
  have e := two i
  apply Fin.ext
  simp [ok,side] at *
  omega

theorem side_not_coarsest : ¬ Coarsest ok side := by
  intro h
  have e := h.2 bridge bridge_sound 2 3 rfl
  contradiction

theorem no_universal (z : Fin 4 → Z) : ¬ Coarsest ok z := by
  intro h
  have eq : z 0 = z 1 :=
    (h.2 side side_sound 0 2 rfl).trans
      ((h.2 bridge bridge_sound 2 3 rfl).trans (h.2 side side_sound 3 1 rfl))
  obtain ⟨d,good⟩ := h.1
  have x : ok 0 (d (z 0)) := good 0
  have y : ok 1 (d (z 1)) := good 1
  rw [eq] at x
  simp [ok] at x y
  omega
end PathExample
