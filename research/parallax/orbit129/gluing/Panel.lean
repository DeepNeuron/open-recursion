import Std

/- Two distinct occurrences of the same derivation are intentional.
   Observe sharing in the elaborated term before proof irrelevance. -/
namespace OrbitGluing
variable (P X Y Z : Prop) (h : P) (seed : P → X) (lift : X → Y) (combine : X → Y → Z)
include h seed lift combine

theorem elm : Z ∧ Z := by
  have x₀ : X := seed h
  have x₁ : X := seed h
  have y₀ : Y := lift x₀
  have y₁ : Y := lift x₁
  have z₀ : Z := combine x₀ y₀
  have z₁ : Z := combine x₁ y₁
  exact And.intro z₀ z₁

theorem ash : Z ∧ Z := by
  have x₀ : X := seed h
  have x₁ : X := seed h
  have y₀ : Y := lift x₀
  have y₁ : Y := lift x₁
  have z₀ : Z := combine x₁ y₀
  have z₁ : Z := combine x₀ y₁
  exact And.intro z₀ z₁

theorem pine : Z ∧ Z := by
  have x₀ : X := seed h
  have x₁ : X := seed h
  have y₀ : Y := lift x₀
  have y₁ : Y := lift x₁
  have z₀ : Z := combine x₀ y₁
  have z₁ : Z := combine x₁ y₀
  exact And.intro z₀ z₁

theorem fir : Z ∧ Z := by
  have x₀ : X := seed h
  have x₁ : X := seed h
  have y₀ : Y := lift x₀
  have y₁ : Y := lift x₁
  have z₀ : Z := combine x₁ y₁
  have z₁ : Z := combine x₀ y₀
  exact And.intro z₀ z₁

theorem yew : Z ∧ Z := by
  have x₀ : X := seed h
  have x₁ : X := seed h
  have y₀ : Y := lift x₁
  have y₁ : Y := lift x₀
  have z₀ : Z := combine x₀ y₀
  have z₁ : Z := combine x₁ y₁
  exact And.intro z₀ z₁

theorem oak : Z ∧ Z := by
  have x₀ : X := seed h
  have x₁ : X := seed h
  have y₀ : Y := lift x₁
  have y₁ : Y := lift x₀
  have z₀ : Z := combine x₁ y₀
  have z₁ : Z := combine x₀ y₁
  exact And.intro z₀ z₁

theorem lime : Z ∧ Z := by
  have x₀ : X := seed h
  have x₁ : X := seed h
  have y₀ : Y := lift x₁
  have y₁ : Y := lift x₀
  have z₀ : Z := combine x₀ y₁
  have z₁ : Z := combine x₁ y₀
  exact And.intro z₀ z₁

theorem cedar : Z ∧ Z := by
  have x₀ : X := seed h
  have x₁ : X := seed h
  have y₀ : Y := lift x₁
  have y₁ : Y := lift x₀
  have z₀ : Z := combine x₁ y₁
  have z₁ : Z := combine x₀ y₀
  exact And.intro z₀ z₁

end OrbitGluing
