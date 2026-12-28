
namespace Lexical

-- A reader can track the dictionary perfectly while inverting every answer.
-- The response pattern determines the orientation only up to a global flip.
def fits (x y z w : Nat) (key : Bool) : Prop :=
  x = key.toNat ∧ y = (!key).toNat ∧ z = key.toNat ∧ w = (!key).toNat

theorem orientations (x y z w : Nat) (key : Bool) :
    pattern x y z w = true ↔ fits x y z w key ∨ fits x y z w (!key) := by
  cases key <;> simp [fits,pattern] <;> omega

theorem exclusive (x y z w : Nat) (key : Bool) :
    ¬ (fits x y z w key ∧ fits x y z w (!key)) := by
  cases key <;> simp [fits] <;> omega

theorem blindCeiling (x y : Nat) (k : Bool) :
    (x == k.toNat).toNat + (x == (!k).toNat).toNat +
    (y == k.toNat).toNat + (y == (!k).toNat).toNat ≤ 2 := by
  have one (z : Nat) : (z == k.toNat).toNat + (z == (!k).toNat).toNat ≤ 1 := by
    cases k <;> cases z with
    | zero => decide
    | succ n => cases n <;> simp
  have := one x
  have := one y
  omega

-- The theorem refers to the collector's actual four dictionary indices.
theorem allMapsIff (r : Row) (o i d : Nat) :
    (hit r o 3 d i && hit r o 4 d i && hit r o 5 d i && hit r o 6 d i) = true ↔
    fits (raw r o 3 d i) (raw r o 4 d i) (raw r o 5 d i) (raw r o 6 d i)
      (truth (decide (2 ≤ i)) (i%2 == 1) false (d == 1)) := by
  unfold hit
  simp [fits, ← reverseDictionary, and_assoc]

inductive Verdict where | supports | refutes | inconclusive deriving DecidableEq
def verdict (literal qualified : Nat) :=
  if literal == 0 then Verdict.inconclusive else
  if qualified == 0 then Verdict.refutes else Verdict.supports

theorem qualification (l q : Nat) (h : q ≤ l) :
    verdict l q = .supports ↔ 0 < q := by
  unfold verdict
  split
  · simp_all
  · split <;> simp_all <;> omega

def bounds (a b n common : Nat) : Bool :=
  common ≤ min a b && a+b ≤ n+common

def depthOK (valid yes hits terms states tables : Nat) : Bool :=
  valid ≤ 96 && yes ≤ valid && hits ≤ valid && tables ≤ 24 &&
  [terms,states].all (fun pairs =>
    2*tables ≤ pairs && pairs ≤ 24+tables &&
    2*pairs ≤ hits && hits ≤ 48+pairs) &&
  hits ≤ 72+tables && terms+states ≤ hits

def changesOK (stableMap stableOrder patternCount perfect : Nat) : Bool :=
  4*perfect ≤ patternCount && 2*patternCount ≤ stableOrder &&
  stableOrder ≤ 192 && stableMap+2*patternCount ≤ 192


-- For two valid labels under opposite meanings, an unchanged reply earns
-- exactly one hit. A switch earns either zero or two. This identity can
-- recover correct switches from fully valid aggregate observations.
theorem swapAccounting (x y key : Bool) :
    (x == key).toNat + (y == !key).toNat =
    (x == y).toNat + 2 * (x == key && y == !key).toNat := by
  cases x <;> cases y <;> cases key <;> decide

theorem uniqueSwitchCount (hits same right : Nat) (h : hits = same + 2*right) :
    right = (hits - same) / 2 := by omega

end Lexical
