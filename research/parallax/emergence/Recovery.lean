import Limits

namespace Birth
variable {S T A Y V : Type}

def both (f : S → A → S) (g : T → A → T) : S ⊕ T → A → S ⊕ T
  | .inl s,a => .inl (f s a)
  | .inr t,a => .inr (g t a)

theorem left (f : S → A → S) (g : T → A → T) (p : S → Y) (q : T → Y)
    (s : S) (w : List A) :
    answer (both f g) (Sum.elim p q) (.inl s) w = answer f p s w := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih => exact ih (f s a)

theorem right (f : S → A → S) (g : T → A → T) (p : S → Y) (q : T → Y)
    (t : T) (w : List A) :
    answer (both f g) (Sum.elim p q) (.inr t) w = answer g q t w := by
  induction w generalizing t with
  | nil => rfl
  | cons a w ih => exact ih (g t a)

/-- The two candidate machines may have unrelated state names and transitions. -/
theorem recover (f : S → A → S) (g : T → A → T) (p : S → Y) (q : T → Y)
    (s : S) (t : T) (xs : List S) (ys : List T) (hx : ∀ i, i ∈ xs)
    (hy : ∀ j, j ∈ ys) (size : xs.length + ys.length ≤ 6)
    (obs : ∀ w : List A, w.length ≤ 4 → answer f p s w = answer g q t w) :
    Future f p s = Future g q t := by
  have st := horizon (both f g) (Sum.elim p q)
    (xs.map Sum.inl ++ ys.map Sum.inr) (by
      rintro (x|y)
      · exact List.mem_append_left _ (List.mem_map.mpr ⟨x,hx x,rfl⟩)
      · exact List.mem_append_right _ (List.mem_map.mpr ⟨y,hy y,rfl⟩))
    5 (by simpa using size)
  have same : Same (both f g) (Sum.elim p q) 5 (.inl s) (.inr t) := by
    intro w hw
    rw [left,right]
    exact obs w (by omega)
  funext w
  simpa only [left,right] using forever _ _ st same w

/-- Any exact predictor must separate histories with a distinguishing
continuation. Conversely the response profile itself is sufficient. -/
theorem sufficient [Nonempty S] (step : S → A → S) (read : S → Y) (label : S → V) :
    (∃ d : V → List A → Y, ∀ s, d (label s) = Future step read s) ↔
    ∀ s t, label s = label t → Future step read s = Future step read t := by
  classical
  constructor
  · rintro ⟨d,h⟩ s t e
    rw [← h s,← h t,e]
  · intro h
    have pick (v : V) : ∃ s, ∀ t, label t = v → Future step read s = Future step read t := by
      by_cases b : ∃ t, label t = v
      · obtain ⟨t,ht⟩ := b
        exact ⟨t,fun u hu => h t u (ht.trans hu.symm)⟩
      · exact ⟨Classical.choice ‹Nonempty S›,fun t ht => (b ⟨t,ht⟩).elim⟩
    exact ⟨fun v => Future step read (Classical.choose (pick v)),
      fun t => Classical.choose_spec (pick (label t)) t rfl⟩

theorem propagate (step : S → A → S) (read : S → Y) (s t : S) (a : A)
    (eq : Future step read s = Future step read t) :
    Future step read (step s a) = Future step read (step t a) :=
  funext fun w => congrFun eq (a::w)

end Birth
