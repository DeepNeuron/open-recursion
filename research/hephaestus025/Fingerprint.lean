import Init

namespace Trust

-- A reference orders its sources A before B before C before D.
-- These coordinates are *current* ranks listed in that reference order.
structure Ranks where
  a : Nat
  b : Nat
  c : Nat
  d : Nat
  deriving DecidableEq, Repr

def agrees (r : Ranks) (bonus : Nat) : Bool :=
  decide (3*r.a < 3*r.b + bonus ∧ 3*r.a < 3*r.c + bonus ∧
          3*r.a < 3*r.d + bonus ∧ 3*r.b < 3*r.c + bonus ∧
          3*r.b < 3*r.d + bonus ∧ 3*r.c < 3*r.d + bonus)

theorem threeChecks (r : Ranks) : agrees r 0 = true ↔
    r.a < r.b ∧ r.b < r.c ∧ r.c < r.d := by
  simp [agrees]
  omega

theorem archiveMatch (r : Ranks) (maxRank : r.d < 4) :
    agrees r 0 = true ↔ r = ⟨0,1,2,3⟩ := by
  rw [threeChecks]
  cases r
  simp at *
  omega

theorem singleNudge (i j : Nat) (different : i ≠ j) :
    3*i < 3*j + 2 ↔ 3*i < 3*j := by omega

-- Both nudges together can overrule a one-step gap, never a two-step gap.
theorem flipLimit (i j : Nat) : 3*i < 3*j + 4 ↔ i ≤ j + 1 := by omega

def orders : List Ranks :=
  (List.range 4).flatMap fun a =>
  (List.range 4).flatMap fun b =>
  (List.range 4).flatMap fun c =>
  (List.range 4).flatMap fun d =>
  if a != b && a != c && a != d && b != c && b != d && c != d then
    [⟨a,b,c,d⟩]
  else []

theorem twentyFour : orders.length = 24 := by decide

theorem fiveBaselines :
    orders.filter (fun r => agrees r 4) =
    [⟨0,1,2,3⟩, ⟨0,1,3,2⟩, ⟨0,2,1,3⟩, ⟨1,0,2,3⟩, ⟨1,0,3,2⟩] := by
  decide

-- No decoder observing only the final self-match can always decide
-- whether it was already present in the quiet arm.
theorem positiveAloneInsufficient :
    ¬ ∃ read : Bool → Bool, ∀ r ∈ orders, read (agrees r 4) = agrees r 0 := by
  rintro ⟨read, ok⟩
  have h := ok ⟨0,1,2,3⟩ (by decide)
  have g := ok ⟨1,0,2,3⟩ (by decide)
  change read true = true at h
  change read true = false at g
  exact Bool.noConfusion (h.symm.trans g)

-- This applies even to a perfect reader of the complete trace when
-- the two actors choose identically.
theorem twins {Actor Trace : Type} (record : Actor → Trace) (a b : Actor)
    (same : record a = record b) (distinct : a ≠ b) :
    ¬ ∃ identify : Trace → Actor, identify (record a) = a ∧ identify (record b) = b := by
  rintro ⟨identify, ha, hb⟩
  exact distinct (ha.symm.trans ((congrArg identify same).trans hb))

#print axioms threeChecks
#print axioms archiveMatch
#print axioms singleNudge
#print axioms flipLimit
#print axioms twentyFour
#print axioms fiveBaselines
#print axioms positiveAloneInsufficient
#print axioms twins
end Trust
