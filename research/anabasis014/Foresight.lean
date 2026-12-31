import Std
namespace Foresight

-- Elements of X are nonempty clamps. A and K select rows of one
-- consistently labelled archive. No response outside A is observed.
variable {X : Type}

def agrees (K y f : X → Prop) := ∀ x, K x → (f x ↔ y x)
def increasing (le : X → X → Prop) (f : X → Prop) :=
  ∀ a b, le a b → f a → f b

def covered (le : X → X → Prop) (A K y : X → Prop) :=
  ∀ x, A x →
    (y x → ∃ z, K z ∧ y z ∧ le z x) ∧
    (¬ y x → ∃ z, K z ∧ ¬ y z ∧ le x z)

-- A positive row needs a retained positive below it. A negative
-- row needs a retained negative above it. These conditions are exact.
theorem monotoneCriterion (le : X → X → Prop)
    (refl : ∀ x, le x x) (trans : ∀ x y z, le x y → le y z → le x z)
    (A K y : X → Prop) (sub : ∀ x, K x → A x)
    (valid : ∀ x z, A x → A z → le x z → y x → y z) :
    (∀ f, increasing le f → (agrees K y f ↔ agrees A y f)) ↔ covered le A K y := by
  constructor
  · intro same
    let low := fun x => ∃ z, K z ∧ y z ∧ le z x
    let high := fun x => ¬ ∃ z, K z ∧ ¬ y z ∧ le x z
    have lm : increasing le low := by
      rintro a b ab ⟨z,k,p,h⟩
      exact ⟨z,k,p,trans z a b h ab⟩
    have hm : increasing le high := by
      rintro a b ab h ⟨z,k,n,bz⟩
      exact h ⟨z,k,n,trans a b z ab bz⟩
    have lv : agrees K y low := by
      intro x k
      constructor
      · rintro ⟨z,kz,p,zx⟩
        exact valid z x (sub z kz) (sub x k) zx p
      · exact fun p => ⟨x,k,p,refl x⟩
    have hv : agrees K y high := by
      intro x k
      constructor
      · intro h
        exact Classical.byContradiction (fun n => h ⟨x,k,n,refl x⟩)
      · rintro p ⟨z,kz,n,xz⟩
        exact n (valid x z (sub x k) (sub z kz) xz p)
    intro x a
    refine ⟨((same low lm).mp lv x a).mpr, ?_⟩
    exact fun n => Classical.byContradiction (fun h => n (((same high hm).mp hv x a).mp h))
  · intro cover f monotone
    constructor
    · intro fit x a
      constructor
      · intro fx
        apply Classical.byContradiction
        intro n
        obtain ⟨z,k,nz,xz⟩ := (cover x a).2 n
        exact nz ((fit z k).mp (monotone x z xz fx))
      · intro p
        obtain ⟨z,k,pz,zx⟩ := (cover x a).1 p
        exact monotone z x zx ((fit z k).mpr pz)
    · exact fun fit x k => fit x (sub x k)

theorem indispensable (le : X → X → Prop) (A K y : X → Prop)
    (h : covered le A K y) (sub : ∀ i, K i → A i) (x : X) (a : A x) [Decidable (y x)]
    (extreme : ∀ z, A z → (y z ↔ y x) → (if y x then le z x else le x z) → z = x)
    : K x := by
  by_cases p : y x
  · obtain ⟨z,k,b,l⟩ := (h x a).1 p
    exact (extreme z (sub z k) (iff_of_true b p) (by simpa [p])) ▸ k
  · obtain ⟨z,k,b,l⟩ := (h x a).2 p
    exact (extreme z (sub z k) (iff_of_false b p) (by simpa [p])) ▸ k

-- Without structural restrictions, alter exactly the omitted answer.
theorem unrestricted (A K y : X → Prop) (x : X) (a : A x) (lost : ¬ K x) :
    ∃ f, agrees K y f ∧ ¬ agrees A y f := by
  classical
  refine ⟨fun z => if z = x then ¬ y z else y z, ?_, ?_⟩
  · intro z k
    have ne : z ≠ x := fun e => lost (e ▸ k)
    simp [ne]
  · intro h
    have impossible := h x a
    simp at impossible

-- This cost is different from selecting raw rows. Any code for future
-- review must distinguish archives with unequal compatibility profiles.
theorem codeCriterion {Archive Query Code : Type} (save : Archive → Code)
    (reply : Archive → Query → Prop) :
    (∃ read : Code → Query → Prop, ∀ a, read (save a) = reply a) ↔
      ∀ a b, save a = save b → reply a = reply b := by
  constructor
  · rintro ⟨read,ok⟩ a b eq
    rw [← ok, ← ok, eq]
  · intro h
    refine ⟨fun c q => ∃ a, save a = c ∧ reply a q, ?_⟩
    intro a
    funext q
    apply propext
    constructor
    · rintro ⟨b,eq,p⟩
      exact h b a eq ▸ p
    · exact fun p => ⟨a,rfl,p⟩

end Foresight
