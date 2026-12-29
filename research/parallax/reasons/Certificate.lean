import Std

/- Point observations of a binary predicate ordered by strength of grounds.
   No probability distribution or weights. -/
namespace Reason

structure Order (X : Type) where
  le : X → X → Prop
  refl : ∀ x, le x x
  chain : ∀ {x y z}, le x y → le y z → le x z
  anti : ∀ {x y}, le x y → le y x → x = y

variable {X : Type} (r : Order X) (f : X → Prop)

def Up := ∀ ⦃x y⦄, r.le x y → f x → f y

def Cert (seen : X → Prop) :=
  ∀ g : X → Prop, Up r g → (∀ x, seen x → (g x ↔ f x)) → ∀ x, g x ↔ f x

def Covers (seen : X → Prop) :=
  (∀ x, f x → ∃ y, seen y ∧ f y ∧ r.le y x) ∧
  (∀ x, ¬ f x → ∃ y, seen y ∧ ¬ f y ∧ r.le x y)

/-- The two extreme completions provide countermodels when a sign is unsupported. -/
theorem certificate_iff (hf : Up r f) (seen : X → Prop) :
    Cert r f seen ↔ Covers r f seen := by
  classical
  constructor
  · intro cert
    constructor
    · let g := fun x => ∃ y, seen y ∧ f y ∧ r.le y x
      have mono : Up r g := by
        rintro x y xy ⟨a,sa,fa,ax⟩
        exact ⟨a,sa,fa,r.chain ax xy⟩
      have matchAt : ∀ x, seen x → (g x ↔ f x) := by
        intro x sx
        exact ⟨fun ⟨_,_,fa,ax⟩ => hf ax fa,fun fx => ⟨x,sx,fx,r.refl x⟩⟩
      exact fun x => (cert g mono matchAt x).mpr
    · let g := fun x => ∀ y, seen y → r.le x y → f y
      have mono : Up r g := fun _ _ xy h z sz yz => h z sz (r.chain xy yz)
      have matchAt : ∀ x, seen x → (g x ↔ f x) :=
        fun x sx => ⟨fun h => h x sx (r.refl x), fun fx _ _ xy => hf xy fx⟩
      intro x nx
      apply Classical.byContradiction
      intro miss
      apply nx
      apply (cert g mono matchAt x).mp
      intro y sy xy
      exact Classical.byContradiction (fun ny => miss ⟨y,sy,ny,xy⟩)
  · rintro ⟨pos,neg⟩ g hg eq x
    constructor
    · intro gx
      apply Classical.byContradiction
      intro nx
      obtain ⟨y,sy,ny,xy⟩ := neg x nx
      exact ny ((eq y sy).mp (hg xy gx))
    · intro fx
      obtain ⟨y,sy,fy,yx⟩ := pos x fx
      exact hg yx ((eq y sy).mpr fy)

def MinYes (x : X) := f x ∧ ∀ y, f y → r.le y x → y = x
def MaxNo (x : X) := ¬ f x ∧ ∀ y, ¬ f y → r.le x y → y = x
def Boundary (x : X) := MinYes r f x ∨ MaxNo r f x

theorem descend (xs : List X) (x : X) (fx : f x) :
    ∃ y, f y ∧ r.le y x ∧ ∀ z ∈ xs, f z → r.le z y → z = y := by
  classical
  induction xs with
  | nil => exact ⟨x,fx,r.refl x,by simp⟩
  | cons a xs ih =>
    obtain ⟨y,fy,yx,low⟩ := ih
    by_cases cut : f a ∧ r.le a y
    · refine ⟨a,cut.1,r.chain cut.2 yx,?_⟩
      intro z hz fz za
      rcases List.mem_cons.mp hz with eq | mem
      · exact eq
      · have zy := low z mem fz (r.chain za cut.2)
        exact r.anti za (by rw [zy]; exact cut.2)
    · refine ⟨y,fy,yx,?_⟩
      intro z hz fz zy
      rcases List.mem_cons.mp hz with rfl | mem
      · exact (cut ⟨fz,zy⟩).elim
      · exact low z mem fz zy

def opposite : Order X where
  le x y := r.le y x
  refl := r.refl
  chain ab bc := r.chain bc ab
  anti ab ba := r.anti ba ab

/-- Exact minimum by inclusion. Omitting any one boundary point fails
    even if every other point, including the interior, is observed. -/
theorem finite_minimum (hf : Up r f) (xs : List X) (all : ∀ x, x ∈ xs)
    (seen : X → Prop) :
    Cert r f seen ↔ ∀ x, Boundary r f x → seen x := by
  rw [certificate_iff r f hf seen]
  constructor
  · rintro ⟨pos,neg⟩ x (⟨fx,m⟩|⟨nx,m⟩)
    · obtain ⟨y,sy,fy,yx⟩ := pos x fx
      exact (m y fy yx) ▸ sy
    · obtain ⟨y,sy,ny,xy⟩ := neg x nx
      exact (m y ny xy) ▸ sy
  · intro hit
    constructor
    · intro x fx
      obtain ⟨y,fy,yx,m⟩ := descend r f xs x fx
      exact ⟨y,hit y (.inl ⟨fy,fun z => m z (all z)⟩),fy,yx⟩
    · intro x nx
      obtain ⟨y,ny,xy,m⟩ := descend (opposite r) (fun z => ¬ f z) xs x nx
      exact ⟨y,hit y (.inr ⟨ny,fun z => m z (all z)⟩),ny,xy⟩

end Reason
