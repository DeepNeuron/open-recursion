import Std

namespace OrbitRings

-- All legs prove X from the same input. The terminal rule keeps both
-- occurrences of each two-event region visible, in a fixed slot order.
variable (P X Y Z : Prop) (h : P) (seed : P → X) (join : X → X → Y)
include h seed join

theorem triangle (finish : X → Y → X → Y → X → Y → Z) : Z := by
  have u0 := seed h
  have u1 := seed h
  have u2 := seed h
  have v0 := join u0 u2
  have v1 := join u1 u0
  have v2 := join u2 u1
  exact finish u0 v0 u1 v1 u2 v2

theorem reverseRing (finish : X → Y → X → Y → X → Y → Z) : Z := by
  have u0 := seed h
  have u1 := seed h
  have u2 := seed h
  have v0 := join u0 u1
  have v1 := join u1 u2
  have v2 := join u2 u0
  exact finish u0 v0 u1 v1 u2 v2

theorem broken (finish : X → Y → X → Y → X → Y → Z) : Z := by
  have u0 := seed h
  have u1 := seed h
  have u2 := seed h
  have v0 := join u0 u0
  have v1 := join u1 u0
  have v2 := join u2 u1
  exact finish u0 v0 u1 v1 u2 v2

theorem shortcut (finish : X → Y → X → Y → X → Y → Z) : Z := by
  have u0 := seed h
  have u1 := seed h
  have u2 := seed h
  have v0 := join u0 u1
  have v1 := join u1 u0
  have v2 := join u2 u1
  exact finish u0 v0 u1 v1 u2 v2

theorem square (finish : X → Y → X → Y → X → Y → X → Y → Z) : Z := by
  have u0 := seed h
  have u1 := seed h
  have u2 := seed h
  have u3 := seed h
  have v0 := join u0 u3
  have v1 := join u1 u0
  have v2 := join u2 u1
  have v3 := join u3 u2
  exact finish u0 v0 u1 v1 u2 v2 u3 v3

end OrbitRings
