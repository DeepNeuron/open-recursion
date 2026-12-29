import Std

namespace Trap

abbrev Law := Int → Int
def F : Law := fun _ => 6
def P : Law := fun b => 4 + 2*b
def legal (bs : List Int) := ∀ b ∈ bs, b = 1 ∨ b = 2 ∨ b = 4

theorem passive (n : Nat) :
    List.replicate n (F 1) = List.replicate n (P 1) := rfl

theorem decisive : F 4 = 6 ∧ P 4 = 12 ∧ F 4 ≠ P 4 := by decide

/-- An integer error between -1 and 1, inclusive. -/
def fits (law : Law) (c b y : Int) :=
  law b + c - 1 ≤ y ∧ y ≤ law b + c + 1

/-- Can both explanations produce one common transcript?
The offsets may differ across explanations, but each is constant across readings.
A witness y may be reused on repetitions. -/
def overlap (f g : Law) (bs : List Int) (u v : Int) :=
  ∀ b ∈ bs, ∃ y, fits f u b y ∧ fits g v b y

def calibrated (bs : List Int) := ¬ overlap F P bs 0 0
def stable (bs : List Int) := ¬ ∃ u v, overlap F P bs u v

theorem calibrated_iff (bs : List Int) (h : legal bs) :
    calibrated bs ↔ 4 ∈ bs := by
  constructor
  · intro separate
    apply Classical.byContradiction; intro missing
    apply separate
    intro b hb
    have loc := h b hb
    have : b ≠ 4 := fun eq => missing (eq ▸ hb)
    exact ⟨7, by unfold fits F P; omega⟩
  · intro here common
    obtain ⟨y, f, p⟩ := common 4 here
    simp only [fits, F, P] at f p
    omega

theorem stable_iff (bs : List Int) (h : legal bs) :
    stable bs ↔ 1 ∈ bs ∧ 4 ∈ bs := by
  constructor
  · intro separate
    constructor
    · apply Classical.byContradiction; intro missing
      apply separate
      refine ⟨0, -4, ?_⟩
      intro b hb
      have loc := h b hb
      have : b ≠ 1 := fun eq => missing (eq ▸ hb)
      exact ⟨b+3, by unfold fits F P; omega⟩
    · apply Classical.byContradiction; intro missing
      apply separate
      refine ⟨0, 0, ?_⟩
      intro b hb
      have loc := h b hb
      have : b ≠ 4 := fun eq => missing (eq ▸ hb)
      exact ⟨7, by unfold fits F P; omega⟩
  · rintro ⟨one, four⟩ ⟨u, v, common⟩
    obtain ⟨x, fx, px⟩ := common 1 one
    obtain ⟨y, fy, py⟩ := common 4 four
    simp only [fits, F, P] at fx px fy py
    omega

theorem sharp :
    calibrated [4] ∧ ¬ calibrated [] ∧ stable [1,4] ∧
    (∀ b, ¬ stable [b]) ∧ ¬ stable [] := by
  refine ⟨(calibrated_iff _ ?_).2 (by simp), ?_,
          (stable_iff _ ?_).2 (by simp), ?_, ?_⟩
  · simp [legal]
  · simp [calibrated, overlap]
  · simp [legal]
  · intro b sep
    apply sep
    refine ⟨0, 6 - P b, ?_⟩
    intro t ht
    simp at ht
    subst t
    exact ⟨6, by unfold fits F; omega⟩
  · simp [stable, overlap]

/-- Even adaptive locations can always receive the identical answer 6
by choosing the new offset after each query and using zero error. -/
theorem drift (f : Law) (b y : Int) : ∃ c, fits f c b y :=
  ⟨y - f b, by unfold fits; omega⟩

theorem difference (c x y : Int) :
    (fits F c 1 x → fits F c 4 y → -2 ≤ y-x ∧ y-x ≤ 2) ∧
    (fits P c 1 x → fits P c 4 y → 4 ≤ y-x ∧ y-x ≤ 8) := by
  unfold fits F P
  omega

theorem unanimous_error :
    (¬ ∃ c, fits F c 1 6 ∧ fits F c 4 12) ∧
    (fits P 0 1 6 ∧ fits P 0 4 12) := by
  constructor
  · rintro ⟨c, h, k⟩
    have := (difference c 6 12).1 h k
    omega
  · unfold fits P
    decide

/-- A rival outside the stipulated pair. -/
def G : Law := fun b => if b = 2 then 14 else 6

theorem blind_endpoints : G 1 = F 1 ∧ overlap F G [1,4] 0 0 := by
  refine ⟨rfl, ?_⟩
  intro b hb
  simp at hb
  rcases hb with rfl | rfl <;> exact ⟨6, by unfold fits F G; decide⟩

theorem interior (u v : Int) :
    ¬ overlap F G [1,2] u v ∧ ¬ overlap P G [1,2] u v := by
  constructor <;> intro common
  all_goals
    obtain ⟨x, a, b⟩ := common 1 (by simp)
    obtain ⟨y, d, e⟩ := common 2 (by simp)
    simp [fits, G, F, P] at a b d e
    omega

/-- Enlarging the family changes both minimum fixed designs. -/
def distinguishThree (bs : List Int) (u v : Int) :=
  ¬ overlap F P bs u v ∧ ¬ overlap F G bs u v ∧ ¬ overlap P G bs u v

theorem needs_two (bs : List Int) (h : distinguishThree bs 0 0) : 2 ∈ bs := by
  apply Classical.byContradiction
  intro missing
  apply h.2.1
  intro b hb
  have ne : b ≠ 2 := fun eq => missing (eq ▸ hb)
  exact ⟨6, by simp [fits, F, G, ne]⟩

theorem three_calibrated (bs : List Int) (h : legal bs) :
    distinguishThree bs 0 0 ↔ 2 ∈ bs ∧ 4 ∈ bs := by
  constructor
  · intro sep
    exact ⟨needs_two bs sep, (calibrated_iff bs h).1 sep.1⟩
  · rintro ⟨two, four⟩
    refine ⟨(calibrated_iff bs h).2 four, ?_, ?_⟩
    all_goals
      intro common
      obtain ⟨y, a, d⟩ := common 2 two
      simp [fits, F, G, P] at a d
      omega

theorem three_stable (bs : List Int) (h : legal bs) :
    (∀ u v, distinguishThree bs u v) ↔ 1 ∈ bs ∧ 2 ∈ bs ∧ 4 ∈ bs := by
  constructor
  · intro sep
    have ends := (stable_iff bs h).1 (by
      rintro ⟨u,v,common⟩
      exact (sep u v).1 common)
    exact ⟨ends.1, needs_two bs (sep 0 0), ends.2⟩
  · rintro ⟨one, two, four⟩ u v
    have restrict : ∀ f g, overlap f g bs u v → overlap f g [1,2] u v := by
      intro f g full b hb
      apply full
      simp at hb
      rcases hb with rfl | rfl <;> assumption
    exact ⟨fun common => (stable_iff bs h).2 ⟨one, four⟩ ⟨u, v, common⟩,
           fun common => (interior u v).1 (restrict _ _ common),
           fun common => (interior u v).2 (restrict _ _ common)⟩

#print axioms passive
#print axioms three_calibrated
#print axioms three_stable
#print axioms decisive
#print axioms calibrated_iff
#print axioms stable_iff
#print axioms sharp
#print axioms drift
#print axioms difference
#print axioms blind_endpoints
#print axioms interior
#print axioms unanimous_error
end Trap
