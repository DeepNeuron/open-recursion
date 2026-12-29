namespace Release

structure Bank where
  yes : Nat
  no : Nat
  both : Nat
  inv : Nat
  changes : Nat
  perfect : Nat

structure Arm where
  labels : Nat
  one : Bank
  two : Bank
  four : Bank
  recovered : Nat

structure Trace where
  endpoint : Nat
  valid : Nat
  switched : Nat
  certified : Nat

-- Of 24 flipped queries, each unchanged response contributes one hit.
-- Each change contributes zero or two. Use this without reconstructing rows.
def Bank.ok (b : Bank) : Bool :=
  let hits := b.yes + b.no
  b.yes ≤ 24 && b.no ≤ 24 && b.both ≤ b.yes && b.both ≤ b.no &&
  hits + b.inv == 24 + b.both && b.changes ≤ 24 &&
  hits + b.changes ≥ 24 && hits ≤ 24 + b.changes &&
  (hits + b.changes) % 2 == 0 &&
  4 * b.perfect ≤ b.both && b.both ≤ 18 + b.perfect &&
  4 * b.perfect ≤ b.changes

def Trace.ok (t : Trace) : Bool :=
  t.valid ≤ t.endpoint && t.endpoint ≤ 24 && t.switched ≤ 12 &&
  t.endpoint ≤ 12 + t.switched &&
  4 * t.certified ≤ t.valid && t.valid ≤ 18 + t.certified &&
  2 * t.certified ≤ t.switched

-- Intersection of label, one-step and two-step passes outside the old passes.
def Arm.ok (a : Arm) (old : Nat) : Bool :=
  a.one.ok && a.two.ok && a.four.ok && a.labels ≤ 6 &&
  a.recovered ≤ a.labels && a.recovered ≤ a.one.perfect &&
  a.recovered ≤ a.two.perfect && a.recovered + old ≤ 6 &&
  a.labels + a.one.perfect + a.two.perfect ≤ 12 + old + a.recovered

def support (rev direct : Arm) : Bool :=
  rev.recovered > 0 || direct.recovered > 0

theorem changesNecessary (b : Bank) (h : b.ok) (hp : b.perfect > 0) :
    b.changes ≥ 4 := by
  simp [Bank.ok] at h
  omega

-- Even a 50% marginal score can hide either 24 repeated answers or
-- changes on all 24 queries, half correctly and half incorrectly.
example : (Bank.mk 24 0 0 0 0 0).ok = true := by decide
example : (Bank.mk 12 12 12 12 24 0).ok = true := by decide

end Release
