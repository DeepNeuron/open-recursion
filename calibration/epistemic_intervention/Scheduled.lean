import Diagnose
namespace Intervention.Location

def subset (qs : List Action) (b : Bool) :=
  qs.filterMap fun a => if a.1 = b then some a.2 else none

theorem partition (qs : List Action) :
    (subset qs false).length + (subset qs true).length = qs.length := by
  induction qs with
  | nil => rfl
  | cons q qs ih =>
    obtain ⟨b,q⟩ := q
    cases b <;> simp [subset,List.filterMap_cons] at ih ⊢ <;> omega

theorem each_five (qs : List Action) (ok : locates (fixed qs)) (b : Bool) :
    5 ≤ (subset qs b).length := by
  apply Classical.byContradiction
  intro few
  obtain ⟨w,d,n⟩ := insufficient (subset qs b) 2 (by omega)
  obtain ⟨f,g,c⟩ := sparse_cover _ n
  apply rival_diff w d b
  apply ok (upstream w,f) (rival w b,g)
  apply (fixed_iff _ _ _ _ _).mpr
  intro q hq
  cases h : mark w b q with
  | none =>
    have v := match_at w d b q g (by simp [h])
    exact ⟨_,.inl rfl,v.1⟩
  | some j =>
    have eq : q.1 = b := by
      by_cases e : q.1 = b
      · exact e
      · simp [mark,e] at h
    have y : j=f ∨ j=g := by
      apply c
      apply List.mem_filterMap.mpr
      exact ⟨q.2,List.mem_filterMap.mpr ⟨q,hq,by simp [eq]⟩,by simpa [mark,eq] using h⟩
    rcases y with rfl|rfl
    · have v := match_at w d b q j (by simp [h])
      exact ⟨_,v.2,.inl rfl⟩
    · have v := match_at w d b q j (by simp [h])
      exact ⟨_,.inl rfl,v.1⟩

def ten := batch.map (fun a => (false,a)) ++ batch.map (fun a => (true,a))

theorem both (w u : State) (overlap : together response w u (fixed ten) []) (b : Bool) :
    active w.1 b = active u.1 b := by
  apply fixed_ok (active w.1 b,w.2) (active u.1 b,u.2)
  apply (fixed_iff _ _ _ _ _).mpr
  intro q mem
  have h : (b,q) ∈ ten := by cases b <;> simp [ten,mem]
  exact (fixed_iff _ _ _ _ _).mp overlap _ h

theorem scheduled : locates (fixed ten) ∧ ten.length = 10 ∧
    ∀ qs, locates (fixed qs) → 10 ≤ qs.length := by
  refine ⟨?_,rfl,?_⟩
  · intro w u overlap
    have inj : ∀ i j : Site, active i false = active j false →
        active i true = active j true → i=j := by decide +kernel
    exact inj _ _ (both w u overlap false) (both w u overlap true)
  · intro qs h
    have a := each_five qs h true
    have b := each_five qs h false
    have := partition qs
    omega

end Intervention.Location
#print axioms Intervention.Location.scheduled
