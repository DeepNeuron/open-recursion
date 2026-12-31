import Evidence
namespace Evidence
variable {S D : Type}

/-- A list of at most b domain IDs can account for all wrong votes. -/
def bounded (domain : S → D) (b : Nat) (fault : S → Prop) :=
  ∃ ds : List D, ds.length ≤ b ∧ ∀ s, fault s → domain s ∈ ds

private theorem length_bound (xs ys : List D) (nd : xs.Nodup)
    (sub : ∀ x ∈ xs, x ∈ ys) : xs.length ≤ ys.length := by
  classical
  induction xs generalizing ys with
  | nil => simp
  | cons a xs ih =>
    have m := sub a (by simp)
    obtain ⟨fresh, rest⟩ := List.nodup_cons.mp nd
    have h := ih (ys.erase a) rest (by
      intro x hx
      have ne : x ≠ a := by intro eq; exact fresh (eq ▸ hx)
      exact (List.mem_erase_of_ne ne).mpr (sub x (by simp [hx])))
    rw [List.length_erase_of_mem m] at h
    cases ys with
    | nil => simp at m
    | cons _ _ => simp at h ⊢; omega

/-- Count distinct domains, even when the committee has many copies per domain.
Under arbitrary faults affecting up to b known domains the threshold is 2b+1. -/
theorem threshold (domain : S → D) (ask : S → Prop) (ids : List D) (b : Nat)
    (nd : ids.Nodup) (rep : ∀ d, d ∈ ids ↔ ∃ s, ask s ∧ domain s = d) :
    separates (bounded domain b) ask ↔ 2*b+1 ≤ ids.length := by
  constructor
  · intro sep
    apply Classical.byContradiction
    intro small
    have h := sep (fun s => domain s ∈ ids.take b) (fun s => domain s ∈ ids.drop b)
      ⟨_,List.length_take_le b ids,fun _ h => h⟩
      ⟨ids.drop b,by rw [List.length_drop]; omega,fun _ h => h⟩
    obtain ⟨s,hs,a,c⟩ := h
    have m : domain s ∈ ids.take b ++ ids.drop b := by
      rw [List.take_append_drop]
      exact (rep _).mpr ⟨s,hs,rfl⟩
    exact (List.mem_append.mp m).elim a c
  · rintro enough f g ⟨xs,hx,xf⟩ ⟨ys,hy,yg⟩
    apply Classical.byContradiction
    intro bad
    have h := length_bound ids (xs ++ ys) nd (by
      intro d hd
      obtain ⟨s,hs,rfl⟩ := (rep _).mp hd
      apply List.mem_append.mpr
      by_cases a : f s
      · exact .inl (xf s a)
      by_cases c : g s
      · exact .inr (yg s c)
      exact False.elim (bad ⟨s,hs,a,c⟩))
    rw [List.length_append] at h
    omega

/-- With an unrestricted common failure, even asking every source fails. -/
theorem common_failure (allowed : (S → Prop) → Prop) (ask : S → Prop)
    (common : allowed (fun _ => True)) : ¬ separates allowed ask := by
  intro sep
  obtain ⟨_,_,h,_⟩ := sep _ _ common common
  exact h trivial

end Evidence
#print axioms Evidence.threshold
#print axioms Evidence.common_failure
