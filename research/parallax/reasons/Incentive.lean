import Certificate

namespace Reason

inductive Rail | judge | costly | easy deriving DecidableEq
open Rail

def below (i j : Rail) := i = j ∨ (i = costly ∧ j = easy)

def rails : Order Rail where
  le := below
  refl i := .inl rfl
  chain := by
    rintro i j k (rfl|⟨rfl,rfl⟩) h
    · exact h
    · rcases h with rfl | ⟨e,_⟩
      · exact .inr ⟨rfl,rfl⟩
      · contradiction
  anti := by
    rintro i j (e|⟨rfl,rfl⟩) h
    · exact e
    · simp [below] at h

variable {X : Type} (r : Order X) (f : X → Prop)

def joint : Order (X × Rail) where
  le a b := r.le a.1 b.1 ∧ rails.le a.2 b.2
  refl _ := ⟨r.refl _,rails.refl _⟩
  chain ab bc := ⟨r.chain ab.1 bc.1,rails.chain ab.2 bc.2⟩
  anti ab ba := Prod.ext (r.anti ab.1 ba.1) (rails.anti ab.2 ba.2)

def goal (p : X × Rail) := f p.1

/-- Characterize exactly which rival policies the order permits. -/
theorem admissible (g : X × Rail → Prop) :
    Up (joint r) g ↔
    (∀ i, Up r (fun x => g (x,i))) ∧ (∀ x, g (x,costly) → g (x,easy)) := by
  constructor
  · intro h
    exact ⟨fun i x y xy => @h (x,i) (y,i) ⟨xy,rails.refl i⟩,
      fun x => @h (x,costly) (x,easy) ⟨r.refl x,.inr ⟨rfl,rfl⟩⟩⟩
  · rintro ⟨mono,ordered⟩ ⟨x,i⟩ ⟨y,j⟩ ⟨xy,ij⟩ hx
    change below i j at ij
    rcases ij with rfl | ⟨rfl,rfl⟩
    · exact mono i xy hx
    · exact ordered y (mono costly xy hx)

theorem lower (x : X) (i : Rail) :
    MinYes (joint r) (goal f) (x,i) ↔ MinYes r f x ∧ i ≠ easy := by
  constructor
  · rintro ⟨fx,m⟩
    refine ⟨⟨fx,fun y fy yx => congrArg Prod.fst
      (m (y,i) fy ⟨yx,rails.refl _⟩)⟩, ?_⟩
    rintro rfl
    have bad := m (x,costly) fx ⟨r.refl _,.inr ⟨rfl,rfl⟩⟩
    simp at bad
  · rintro ⟨⟨fx,m⟩,ne⟩
    refine ⟨fx,?_⟩
    rintro ⟨y,j⟩ fy ⟨yx,ji⟩
    apply Prod.ext (m y fy yx)
    exact ji.resolve_right (fun e => ne e.2)

theorem upper (x : X) (i : Rail) :
    MaxNo (joint r) (goal f) (x,i) ↔ MaxNo r f x ∧ i ≠ costly := by
  constructor
  · rintro ⟨nx,m⟩
    refine ⟨⟨nx,fun y ny xy => congrArg Prod.fst
      (m (y,i) ny ⟨xy,rails.refl _⟩)⟩, ?_⟩
    rintro rfl
    have bad := m (x,easy) nx ⟨r.refl _,.inr ⟨rfl,rfl⟩⟩
    simp at bad
  · rintro ⟨⟨nx,m⟩,ne⟩
    refine ⟨nx,?_⟩
    rintro ⟨y,j⟩ ny ⟨xy,ij⟩
    apply Prod.ext (m y ny xy)
    exact (ij.resolve_right (fun e => ne e.1)).symm

/-- At each minimal yes require judgment and costly behavior. At each
    maximal no require judgment and convenient behavior. -/
theorem paired_minimum (hf : Up r f) (xs : List X) (all : ∀ x, x ∈ xs)
    (seen : X × Rail → Prop) :
    Cert (joint r) (goal f) seen ↔
    (∀ x, MinYes r f x → seen (x,judge) ∧ seen (x,costly)) ∧
    (∀ x, MaxNo r f x → seen (x,judge) ∧ seen (x,easy)) := by
  let cells := xs.flatMap fun x => [(x,judge),(x,costly),(x,easy)]
  have complete : ∀ p : X × Rail, p ∈ cells := by
    rintro ⟨x,i⟩
    apply List.mem_flatMap.mpr
    exact ⟨x,all x,by cases i <;> simp⟩
  have mono : Up (joint r) (goal f) := fun _ _ xy => hf xy.1
  rw [finite_minimum _ _ mono cells complete]
  constructor
  · intro h
    exact ⟨fun x m => ⟨h _ (.inl ((lower r f x judge).mpr ⟨m,by decide⟩)),
      h _ (.inl ((lower r f x costly).mpr ⟨m,by decide⟩))⟩,
      fun x m => ⟨h _ (.inr ((upper r f x judge).mpr ⟨m,by decide⟩)),
      h _ (.inr ((upper r f x easy).mpr ⟨m,by decide⟩))⟩⟩
  · rintro ⟨pos,neg⟩ ⟨x,i⟩ (l|u)
    · obtain ⟨m,ne⟩ := (lower r f x i).mp l
      cases i
      · exact (pos x m).1
      · exact (pos x m).2
      · contradiction
    · obtain ⟨m,ne⟩ := (upper r f x i).mp u
      cases i
      · exact (neg x m).1
      · contradiction
      · exact (neg x m).2

end Reason
