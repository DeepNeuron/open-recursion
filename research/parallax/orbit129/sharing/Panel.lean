import Std

namespace OrbitSharing
variable (P X Y : Prop) (h : P) (seed : P → X) (join : X → X → X → X → Y)
include h seed join

theorem oak : Y ∧ Y := by
  have x : X := seed h
  have z : X := seed h
  have y : Y := join x x z z
  exact And.intro y y

theorem fir : Y ∧ Y := by
  have x : X := seed h
  have z : X := seed h
  have y : Y := join x z x z
  exact And.intro y y

theorem ash : Y ∧ Y := by
  have x : X := seed h
  have z : X := seed h
  have y : Y := join x z z x
  exact And.intro y y

theorem elm : Y ∧ Y := by
  have x : X := seed h
  have z : X := seed h
  have y : Y := join z z x x
  exact And.intro y y

theorem yew : Y ∧ Y := by
  have x : X := seed h
  have z : X := seed h
  have y : Y := join z x z x
  exact And.intro y y

theorem pine : Y ∧ Y := by
  have x : X := seed h
  have z : X := seed h
  have y : Y := join z x x z
  exact And.intro y y

theorem escape : Y ∧ X := by
  have x : X := seed h
  have z : X := seed h
  have y : Y := join x x z z
  exact And.intro y x

end OrbitSharing
