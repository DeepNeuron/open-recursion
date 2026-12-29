import Certificate

namespace Reason
variable {X V : Type} (r : Order X) (f : X → Prop)

/-- An ordered pair can already be forced while other cases are unresolved.
    f supplies existence of one consistent completion. Only observed entries
    of f are used in the two witnesses. -/
theorem forced_pair (hf : Up r f) (seen : X → Prop) (x y : X) :
    (∀ g : X → Prop, Up r g → (∀ z, seen z → (g z ↔ f z)) → g x ∧ ¬ g y) ↔
    (∃ a, seen a ∧ f a ∧ r.le a x) ∧ (∃ b, seen b ∧ ¬ f b ∧ r.le y b) := by
  classical
  constructor
  · intro every
    constructor
    · let lo := fun z => ∃ a, seen a ∧ f a ∧ r.le a z
      have mono : Up r lo := by
        rintro u v uv ⟨a,sa,fa,au⟩
        exact ⟨a,sa,fa,r.chain au uv⟩
      exact (every lo mono (fun z sz =>
        ⟨fun ⟨_,_,fa,az⟩ => hf az fa,fun fz => ⟨z,sz,fz,r.refl z⟩⟩)).1
    · let hi := fun z => ∀ b, seen b → r.le z b → f b
      have mono : Up r hi := fun _ _ uv h b sb vb => h b sb (r.chain uv vb)
      have neg := (every hi mono (fun z sz =>
        ⟨fun h => h z sz (r.refl z),fun fz _ _ zb => hf zb fz⟩)).2
      apply Classical.byContradiction
      exact fun miss => neg (fun b sb yb =>
        Classical.byContradiction (fun nb => miss ⟨b,sb,nb,yb⟩))
  · rintro ⟨⟨a,sa,fa,ax⟩,⟨b,sb,nb,yb⟩⟩ g hg agree
    exact ⟨hg ax ((agree a sa).mpr fa),fun gy => nb ((agree b sb).mp (hg yb gy))⟩

theorem outside_vocabulary (old : X → V) (x y : X) (aliasing : old x = old y)
    (split : f x ∧ ¬ f y) : ¬ ∃ d : V → Prop, ∀ z, d (old z) ↔ f z := by
  rintro ⟨d,eq⟩
  have hx := (eq x).mpr split.1
  rw [aliasing] at hx
  exact split.2 ((eq y).mp hx)

/-- The smallest upward closure of the observed positive judgments is
    a consistent completion when no positive lies below a negative. -/
theorem consistent (seen : X → Prop) :
    (∃ g : X → Prop, Up r g ∧ ∀ x, seen x → (g x ↔ f x)) ↔
    ∀ a b, seen a → seen b → r.le a b → f a → f b := by
  constructor
  · rintro ⟨g, hg,eq⟩ a b sa sb ab fa
    exact (eq b sb).mp (hg ab ((eq a sa).mpr fa))
  · intro h
    refine ⟨fun x => ∃ a, seen a ∧ f a ∧ r.le a x,?_,?_⟩
    · rintro x y xy ⟨a,sa,fa,ax⟩
      exact ⟨a,sa,fa,r.chain ax xy⟩
    · exact fun x sx => ⟨fun ⟨a,sa,fa,ax⟩ => h a x sa sx ax fa,
        fun fx => ⟨x,sx,fx,r.refl x⟩⟩

end Reason
