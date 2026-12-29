import Obstruction

namespace OrbitLoop

-- Supplemental example. The solution subsets now coincide literally.
def T : M := ⟨1,2,2,1⟩
def triple (m : M) : Circuit := ⟨m,m,m⟩

theorem same_fixed (x : F) :
    loop (triple N) x = x ↔ loop (triple T) x = x := by
  exact (by decide : ∀ a b : R, loop (triple N) (a,b) = (a,b) ↔
    loop (triple T) (a,b) = (a,b)) x.1 x.2

theorem same_sections (x y z : F) :
    Section (triple N) x y z ↔ Section (triple T) x y z := by
  have h : ∀ a b : R, loop (triple N) (a,b) = (a,b) →
      act N (a,b) = (a,b) ∧ act T (a,b) = (a,b) := by decide
  rw [sections, sections, ← same_fixed]
  by_cases hx : loop (triple N) x = x
  · obtain ⟨n,t⟩ := h x.1 x.2 hx
    simp only [triple, n, t]
  · simp [hx]

-- Negation commutes with every additive bijection. An intertwiner
-- would force the two return maps to agree everywhere, even off the solutions.
theorem no_lift : ¬ Glues true (triple N) (triple T) := by
  intro h
  have good : Good (triple N) ∧ Good (triple T) := by unfold Good Reversible; decide
  obtain ⟨u,e⟩ := (criterion good.1 good.2).mp h
  have neg (x : F) : loop (triple N) x = add (add x x) x :=
    (by decide : ∀ a b : R, loop (triple N) (a,b) = add (add (a,b) (a,b)) (a,b)) x.1 x.2
  have q := e (u.g (1,0))
  rw [neg, u.law rfl, u.law rfl, u.right] at q
  exact (by decide : add (add (1,0) (1,0)) (1,0) ≠ loop (triple T) (1,0)) q

end OrbitLoop
