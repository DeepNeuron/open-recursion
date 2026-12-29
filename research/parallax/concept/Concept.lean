import Std

/- A response may itself be a vector over interventions, including
   a protected answer to a challenge. No appeal to internal semantics. -/
namespace Concept
variable {C A V Z P : Type}

def Sound (ok : C → A → Prop) (f : C → A) := ∀ c, ok c (f c)
def Fits (ok : C → A → Prop) (v : C → V) := ∃ d : V → A, Sound ok (d ∘ v)
def Determines (v : C → V) (z : C → Z) := ∀ x y, v x = v y → z x = z y

theorem factor_iff [Nonempty Z] (v : C → V) (z : C → Z) :
    Determines v z ↔ ∃ d : V → Z, z = d ∘ v := by
  classical
  constructor
  · intro same
    have choose (u : V) : ∃ a, ∀ c, v c = u → z c = a := by
      by_cases h : ∃ x, v x = u
      · obtain ⟨x,hx⟩ := h
        exact ⟨z x,fun c hc => same c x (hc.trans hx.symm)⟩
      · exact ⟨Classical.choice (inferInstance : Nonempty Z),
          fun c hc => False.elim (h ⟨c,hc⟩)⟩
    exact ⟨fun u => Classical.choose (choose u),funext fun c =>
      Classical.choose_spec (choose (v c)) c rfl⟩
  · rintro ⟨d,rfl⟩ x y eq
    exact congrArg d eq

/-- If the old vocabulary cannot support ANY adequate rule, each
    successful update must separate some previously identical cases.
    Different rules may separate different pairs. -/
theorem new_information_iff [Nonempty A] (ok : C → A → Prop) (v : C → V) :
    ¬ Fits ok v ↔ ∀ f, Sound ok f → ∃ x y, v x = v y ∧ f x ≠ f y := by
  classical
  constructor
  · intro no f good
    apply Classical.byContradiction
    intro unsplit
    have det : Determines v f := fun x y eq =>
      Classical.byContradiction fun ne => unsplit ⟨x,y,eq,ne⟩
    obtain ⟨d,rfl⟩ := (factor_iff v f).mp det
    exact no ⟨d,good⟩
  · rintro must ⟨d,good⟩
    obtain ⟨x,y,eq,ne⟩ := must _ good
    exact ne (congrArg d eq)

def Joint (ok : C → A → Prop) (p : C → P) (c : C) (r : A × P) :=
  ok c r.1 ∧ r.2 = p c

/-- The challenge is checked separately even if the chosen action
    never changes. Existence of a decoder does not say it is deployed. -/
theorem joint_iff [Nonempty P] (ok : C → A → Prop) (p : C → P) (z : C → Z) :
    Fits (Joint ok p) z ↔ Fits ok z ∧ Determines z p := by
  constructor
  · rintro ⟨d,h⟩
    refine ⟨⟨Prod.fst ∘ d,fun c => (h c).1⟩,?_⟩
    intro x y eq
    exact (h x).2.symm.trans ((congrArg (Prod.snd ∘ d) eq).trans (h y).2)
  · rintro ⟨⟨d,h⟩,det⟩
    obtain ⟨g,rfl⟩ := (factor_iff z p).mp det
    exact ⟨fun w => (d w,g w), fun c => ⟨h c,rfl⟩⟩

def Compatible (ok : C → A → Prop) (x y : C) := ∃ a, ok x a ∧ ok y a

/-- A sufficient concept is coarsest when EVERY successful response
    determines it. This compares partitions, regardless of label names. -/
def Coarsest (ok : C → A → Prop) (z : C → Z) :=
  Fits ok z ∧ ∀ f, Sound ok f → Determines f z

theorem universal (ok : C → A → Prop) (z : C → Z) (v : C → V)
    (h : Coarsest ok z) (fine : Fits ok v) : Determines v z := by
  obtain ⟨d,hd⟩ := fine
  exact fun x y eq => h.2 _ hd x y (congrArg d eq)

theorem unique_partition (ok : C → A → Prop) (z : C → Z) (v : C → V)
    (h : Coarsest ok z) (g : Coarsest ok v) :
    ∀ x y, z x = z y ↔ v x = v y :=
  fun x y => ⟨universal ok v z g h.1 x y,universal ok z v h g.1 x y⟩

theorem merge_iff (ok : C → A → Prop) (live : ∀ c, ∃ a, ok c a) (x y : C) :
    Compatible ok x y ↔ ∃ f, Sound ok f ∧ f x = f y := by
  classical
  constructor
  · rintro ⟨a,hx,hy⟩
    refine ⟨fun c => if c = x ∨ c = y then a else Classical.choose (live c),?_,by simp⟩
    intro c
    dsimp only
    split
    · next e => rcases e with rfl | rfl <;> assumption
    · exact Classical.choose_spec (live c)
  · rintro ⟨f,h,e⟩
    exact ⟨f x,h x,e.symm ▸ h y⟩

theorem coarsest_iff (ok : C → A → Prop) (live : ∀ c, ∃ a, ok c a) (z : C → Z) :
    Coarsest ok z ↔ Fits ok z ∧ ∀ x y, Compatible ok x y → z x = z y := by
  constructor
  · intro h
    refine ⟨h.1,?_⟩
    intro x y comp
    obtain ⟨f,good,eq⟩ := (merge_iff ok live x y).mp comp
    exact h.2 f good x y eq
  · rintro ⟨fit,joins⟩
    exact ⟨fit,fun f good x y eq => joins x y ((merge_iff ok live x y).mpr ⟨f,good,eq⟩)⟩

/-- Reflexive transitive closure of compatible pairs. -/
inductive Linked (ok : C → A → Prop) (x : C) : C → Prop where
  | here : Linked ok x x
  | step {y z} : Linked ok x y → Compatible ok y z → Linked ok x z

theorem component_iff (ok : C → A → Prop) (live : ∀ c, ∃ a, ok c a) :
    (∃ f : C → A, Coarsest ok f) ↔ ∀ x, ∃ a, ∀ y, Linked ok x y → ok y a := by
  classical
  constructor
  · rintro ⟨f,h⟩ x
    obtain ⟨⟨d,good⟩,joins⟩ := (coarsest_iff ok live f).mp h
    refine ⟨d (f x),?_⟩
    intro y path
    have eq : f x = f y := by
      induction path with
      | here => rfl
      | step _ comp ih => exact ih.trans (joins _ _ comp)
    rw [eq]
    exact good y
  · intro common
    let region := fun x => Linked ok x
    have invariant (x y : C) (comp : Compatible ok x y) : region x = region y := by
      obtain ⟨a,hx,hy⟩ := comp
      have liftPath (i j k : C) (edge : Compatible ok i j) (path : Linked ok j k) :
          Linked ok i k := by
        induction path with
        | here => exact .step .here edge
        | step _ e ih => exact .step ih e
      funext c
      exact propext ⟨liftPath y x c ⟨a,hy,hx⟩,liftPath x y c ⟨a,hx,hy⟩⟩
    -- Choose one answer per region. Re-choosing independently by case
    -- would lose the equality between compatible cases.
    have ex (s : C → Prop) (witnessed : ∃ x, region x = s) : ∃ a, ∀ y, s y → ok y a := by
        obtain ⟨x,rfl⟩ := witnessed
        exact common x
    let pick := fun x => Classical.choose (ex (region x) ⟨x,rfl⟩)
    have equal (x y : C) (e : region x = region y) : pick x = pick y := by
      unfold pick
      congr 1
      rw [e]
    refine ⟨pick,(coarsest_iff ok live pick).mpr ⟨⟨id,?_⟩,fun x y e => equal x y (invariant x y e)⟩⟩
    exact fun c => Classical.choose_spec (ex (region c) ⟨c,rfl⟩) c .here

end Concept
