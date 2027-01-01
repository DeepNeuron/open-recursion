import Init

/- A semantic audit. Fault sets can overlap and may depend on the world.
   Each faulty channel may emit any value, including the correct one. -/
namespace Closure

variable {W I V : Type}

/-- A nonempty outer cell is essential. The proposition under review
    is deliberately absent from the compatibility test. -/
def Valid (cell A : W → Prop) : Prop :=
  (∃ w, cell w) ∧ ∀ w, cell w → A w

theorem exact_audit (cell A : W → Prop) :
    Valid cell A ↔ (∃ w, cell w) ∧ ¬ ∃ w, cell w ∧ ¬ A w := by
  constructor
  · rintro ⟨h, certify⟩
    exact ⟨h, fun ⟨w, hw, bad⟩ => bad (certify w hw)⟩
  · rintro ⟨h, noBad⟩
    refine ⟨h, ?_⟩
    intro w hw
    exact Classical.byContradiction (fun bad => noBad ⟨w, hw, bad⟩)

theorem circular (cell A : W → Prop) :
    Valid (fun w => cell w ∧ A w) A ↔ ∃ w, cell w ∧ A w :=
  ⟨fun h => h.1, fun h => ⟨h, fun _ hw => hw.2⟩⟩

theorem lift_audit (cell A Q : W → Prop) (h : Valid cell A)
    (bridge : ∀ w, A w → Q w) : Valid cell Q :=
  ⟨h.1, fun w hw => bridge w (h.2 w hw)⟩

def Fits (code : W → I → V) (allowed : W → (I → Prop) → Prop)
    (reading : I → V) (w : W) : Prop :=
  ∃ f, allowed w f ∧ ∀ i, ¬ f i → reading i = code w i

/-- Two explanations can share a transcript exactly when the union
    of two admissible fault sets can hide every disagreement. -/
theorem overlap (code : W → I → V) (allowed : W → (I → Prop) → Prop)
    (x y : W) :
    (∃ r, Fits code allowed r x ∧ Fits code allowed r y) ↔
    ∃ f g, allowed x f ∧ allowed y g ∧
      ∀ i, code x i ≠ code y i → f i ∨ g i := by
  classical
  constructor
  · rintro ⟨r, ⟨f, hf, left⟩, ⟨g, hg, right⟩⟩
    refine ⟨f, g, hf, hg, ?_⟩
    intro i diff
    by_cases hx : f i
    · exact Or.inl hx
    · exact Or.inr (by
        apply Classical.byContradiction
        intro hy
        exact diff ((left i hx).symm.trans (right i hy)))
  · rintro ⟨f, g, hf, hg, cover⟩
    refine ⟨fun i => if f i then code y i else code x i,
      ⟨f, hf, fun i hi => if_neg hi⟩, ⟨g, hg, ?_⟩⟩
    intro i hi
    by_cases hx : f i
    · exact if_pos hx
    · simp only [if_neg hx]
      exact Classical.byContradiction (fun h => (cover i h).elim hx hi)

/-- Only opposite answers must be separated. No trusted channel identity
    or global state reconstruction is required. -/
theorem separation (code : W → I → V) (allowed : W → (I → Prop) → Prop)
    (A : W → Prop) :
    (∀ r x y, Fits code allowed r x → Fits code allowed r y → A x → A y) ↔
    ∀ x y, A x → ¬ A y → ∀ f g, allowed x f → allowed y g →
      ∃ i, code x i ≠ code y i ∧ ¬ f i ∧ ¬ g i := by
  classical
  constructor
  · intro h x y ax ay f g hf hg
    apply Classical.byContradiction
    intro no
    have cover : ∀ i, code x i ≠ code y i → f i ∨ g i := by
      intro i hi
      by_cases hx : f i
      · exact .inl hx
      · exact .inr (Classical.byContradiction (fun hy => no ⟨i, hi, hx, hy⟩))
    obtain ⟨r, rx, ry⟩ := (overlap code allowed x y).mpr ⟨f, g, hf, hg, cover⟩
    exact ay (h r x y rx ry ax)
  · intro h r x y rx ry ax
    apply Classical.byContradiction
    intro ay
    obtain ⟨f, g, hf, hg, cover⟩ := (overlap code allowed x y).mp ⟨r, rx, ry⟩
    obtain ⟨i, diff, hx, hy⟩ := h x y ax ay f g hf hg
    exact (cover i diff).elim hx hy

/-- A counterworld with unrestricted common-mode failure can mimic any
    report, even if the instrument list is infinite. -/
theorem common_cause (code : W → I → V) (allowed : W → (I → Prop) → Prop)
    (A : W → Prop) (w : W) (bad : ¬ A w) (all : allowed w (fun _ => True))
    (r : I → V) : ¬ Valid (Fits code allowed r) A := by
  intro certified
  exact bad (certified.2 w ⟨_, all, fun _ hi => False.elim (hi trivial)⟩)

/-- Once a fault set explains a reading, every admissible superset
    also explains it. Thus the reading cannot validate a property of
    the latent fault set that fails for an admissible superset. -/
theorem dormant (code : W → I → V) (allowed : W → (I → Prop) → Prop)
    (w : W) (r : I → V) (f g : I → Prop) (sub : ∀ i, f i → g i)
    (matchesOutside : ∀ i, ¬ f i → r i = code w i) (hg : allowed w g)
    (safe : (I → Prop) → Prop) (bad : ¬ safe g) :
    ¬ Valid (fun h => allowed w h ∧ ∀ i, ¬ h i → r i = code w i) safe := by
  intro certified
  exact bad (certified.2 g ⟨hg, fun i hi =>
    matchesOutside i (fun fi => hi (sub i fi))⟩)

#print axioms exact_audit
#print axioms circular
#print axioms lift_audit
#print axioms overlap
#print axioms separation
#print axioms common_cause
#print axioms dormant

end Closure
