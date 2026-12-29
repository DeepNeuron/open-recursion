import Temporal
open CIP002

/- provenance: chatgpt; requested_by: deep-prasad; model: gpt-6.2;
   date: 2026-12-26; limitation_origin: unknown.
   Frozen expectations before candidate execution; author tests, not external verification. -/

def a : Event := {
  edge := 1, key := { source := 10, target := 20, scope := 7, axis := 1, kind := .control },
  revision := 0, observedAt := 5, start := 1, stop := none,
  status := .verified, strength := 4, evidence := 101
}
def b : Event := {
  edge := 2, key := { source := 20, target := 30, scope := 7, axis := 1, kind := .control },
  revision := 0, observedAt := 6, start := 2, stop := none,
  status := .verified, strength := 2, evidence := 102
}
def ancestry : Event := {
  edge := 3, key := { source := 10, target := 30, scope := 7, axis := 1, kind := .ancestry },
  revision := 0, observedAt := 6, start := 1, stop := none,
  status := .verified, strength := 0, evidence := 103
}
def retract : Event := { a with revision := 1, observedAt := 20, start := 3,
  status := .withdrawn, strength := 0, evidence := 104 }
def revised : Event := { a with revision := 1, observedAt := 20, start := 3,
  strength := 6, stop := some 10, evidence := 105 }

-- Historical knowledge, late correction, boundaries and future-effective updates.
example : view [a] 1 1 4 = some .unrecorded := by decide
example : view [a] 1 1 5 = some (.control 4) := by decide
example : view [a] 1 0 30 = some .unrecorded := by decide
example : view [a, retract] 1 4 19 = some (.control 4) := by decide
example : view [a, retract] 1 4 20 = some .inactive := by decide
example : view [a, retract] 1 2 20 = some (.control 4) := by decide
example : view [a, revised] 1 9 20 = some (.control 6) := by decide
example : view [a, revised] 1 10 20 = some .inactive := by decide
example : view [a, revised] 1 11 20 = some .inactive := by decide
example : view [a, revised] 1 11 19 = some (.control 4) := by decide
example : view [a, { revised with start := 30, stop := none }] 1 29 20 = some (.control 4) := by decide
example : view [a, { revised with start := 30, stop := none }] 1 30 20 = some (.control 6) := by decide
example : view [a, { revised with observedAt := 5 }] 1 3 5 = some (.control 6) := by decide
example : view [a, { revised with status := .contested }] 1 4 20 = some .uncertain := by decide
example : view [a, { revised with status := .declared }] 1 4 20 = some .uncertain := by decide
example : view [a, b, ancestry] 3 5 6 = some .ancestry := by decide
example : view [a, b, ancestry, retract] 3 5 20 = some .ancestry := by decide
example : view [a, b] 999 3 6 = some .unrecorded := by decide

-- Whole-history admission, tie order, identity and shape.
example : replay [a, b, ancestry, retract] = some [a, b, ancestry, retract] := by decide
example : replay [a, a] = none := by decide
example : replay [{ a with revision := 1 }] = none := by decide
example : replay [a, { revised with revision := 2 }] = none := by decide
example : replay [a, { revised with observedAt := 4 }] = none := by decide
example : replay [a, { revised with key := { a.key with target := 99 } }] = none := by decide
example : replay [a, { revised with key := { a.key with scope := 99 } }] = none := by decide
example : replay [a, { revised with key := { a.key with axis := 2 } }] = none := by decide
example : replay [a, { revised with key := { a.key with kind := .ancestry }, strength := 0 }] = none := by decide
example : replay [{ a with evidence := 0 }] = none := by decide
example : replay [{ a with stop := some 1 }] = none := by decide
example : replay [{ a with stop := some 0 }] = none := by decide
example : replay [{ a with key := { a.key with target := 10 } }] = none := by decide
example : replay [{ a with key := { a.key with axis := 6 } }] = none := by decide
example : replay [{ a with strength := 0 }] = none := by decide
example : replay [{ ancestry with strength := 9 }] = none := by decide
example : view [a, a] 1 3 30 = none := by decide

-- Exact paths: bottleneck, non-amplification, scope, axis, chronology, no cycles.
example : pathBound [a, b] 3 6 7 1 10 30 [a, b] = some 2 := by decide
example : pathBound [a, b] 3 6 7 1 10 20 [a] = some 4 := by decide
example : pathBound [a, b] 3 6 7 1 10 10 [] = none := by decide
example : pathBound [a, b] 3 5 7 1 10 30 [a, b] = none := by decide
example : pathBound [a, b] 1 6 7 1 10 30 [a, b] = none := by decide
example : pathBound [a, b, retract] 4 20 7 1 10 30 [a, b] = none := by decide
example : pathBound [a, b, retract] 4 19 7 1 10 30 [a, b] = some 2 := by decide
example : pathBound [a, b, ancestry] 3 6 7 1 10 30 [ancestry] = none := by decide
example : pathBound [a, b] 3 6 8 1 10 30 [a, b] = none := by decide
example : pathBound [a, b] 3 6 7 2 10 30 [a, b] = none := by decide
example : pathBound [a, b] 3 6 7 1 10 20 [a, b] = none := by decide
example : pathBound [a, b] 3 6 7 1 10 30 [b, a] = none := by decide
example : pathBound [a, b] 3 6 7 1 10 30 [{ a with strength := 100 }, b] = none := by decide
def c : Event := { b with edge := 4, key := { b.key with source := 30, target := 10 },
  observedAt := 7, evidence := 106 }
example : pathBound [a, b, c] 3 7 7 1 10 10 [a, b, c] = none := by decide
example : pathBound [a, b, revised] 4 20 7 1 10 30 [a, b] = none := by decide
example : pathBound [a, b, revised] 4 20 7 1 10 30 [revised, b] = some 2 := by decide
example : pathBound [a, b, { revised with status := .contested }] 4 20 7 1 10 30
  [{ revised with status := .contested }, b] = none := by decide
example : pathBound [a, a, b] 3 6 7 1 10 30 [a, b] = none := by decide
