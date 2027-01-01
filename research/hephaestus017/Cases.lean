import Price

namespace Minds

def target : Option Point := some (3,7)
def sizes (t : Option Point) : List Nat :=
  (List.range 9).map (fun d => volume d t (common d))

theorem sweep :
    sizes target = [8,4,2,0,0,0,0,0,0] ∧
    sizes none = [24,18,12,8,4,2,0,0,0] := by decide

theorem matched (k : Nat) :
    (possible true 0 target k ↔ 8 ≤ k) ∧ (possible false 0 target k ↔ 24 ≤ k) ∧
    (possible true 0 none k ↔ 24 ≤ k) ∧ (possible false 0 none k ↔ 72 ≤ k) := by
  simp only [price]
  exact ⟨Iff.rfl, Iff.rfl, Iff.rfl, Iff.rfl⟩

theorem priority (shared : Bool) :
    possible shared 3 target 0 ∧ ¬possible shared 3 none 0 := by
  simp only [price]
  cases shared <;> decide

/-- At six the test has no compulsory protection left. Voluntary
protection of every original claim remains possible at no cost. -/
theorem limit_of_grid (shared : Bool) :
    possible shared 6 none 0 ∧
      (legal (fun _ => base) ∧ base (3,7) = true ∧
        payments shared 6 (fun _ => base) (common 6) = 0) := by
  refine ⟨?_, ⟨?_, fun _ => base_mono⟩, by decide, ?_⟩
  · rw [price]; cases shared <;> decide
  · simp [Fits, base]
  · cases shared <;> decide

/-- A nonvacuous transfer on an unbounded loss scale. Every finite
allowance leaves a declined trade if even this one comparison is licensed. -/
theorem beyond_grid (d : Nat) (p : Policy) (shared : Bool) (ok : legal p)
    (free : cost shared (scene p d (2,3)) = 0) : p .o (2,3+d) = true := by
  cases h : p .o (2,3+d) with
  | true => rfl
  | false =>
    have bad := cube_lower shared (scene p d (2,3)) ok.1.1 h
    rw [free] at bad
    cases shared <;> contradiction

/-- Erasing the bearer premise leaves an exclusion rule compatible with
all other comparisons, the complete self rule and the same direct access. -/
def special : Policy
  | .s | .m | .l | .ml => base
  | _ => fun _ => false

theorem relationship_only : legal special ∧ (∀ x, special .o x = false) ∧
    ∀ d x, medium (scene special d x) = false ∧ language (scene special d x) = false := by
  refine ⟨⟨?_, ?_⟩, fun _ => rfl, ?_⟩
  · simp [Fits, special, base]
  · intro n
    cases n <;> first | exact base_mono | exact fun _ _ _ h => h
  · intro d x
    simp [scene, special, medium, language, lost]

#print axioms sweep
#print axioms matched
#print axioms priority
#print axioms limit_of_grid
#print axioms beyond_grid
#print axioms relationship_only
end Minds
