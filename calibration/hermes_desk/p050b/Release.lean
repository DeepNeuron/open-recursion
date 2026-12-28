
namespace Integrity

-- Checking a longer prefix moves the first fault without erasing it.
theorem prefixFault (s : Nat) (f : Nat → Nat) (fs : List (Nat → Nat))
    (xs : List Nat) (i : Nat) (h : first (f s) fs xs = some i) :
    first s (f :: fs) (f s :: xs) = some (i+1) := by
  simp [first, h]

-- Two judgments on one rule set. One path is valid, the other invalid.
theorem pairedAccounting (clean bad : Bool) :
    clean.toNat + (!bad).toNat + (!clean && bad).toNat =
    1 + (clean && !bad).toNat := by
  cases clean <;> cases bad <;> decide

structure Cell where
  accept : Nat
  reject : Nat
  paired : Nat
  inverted : Nat
  changed : Nat
  audit : Nat
  cleanLoc : Nat
  badLoc : Nat
  jointBad : Nat
  joint : Nat
  endReject : Nat
  endLoc : Nat
  endJoint : Nat
  deriving Inhabited

def intersection (n a b ab : Nat) : Bool :=
  a ≤ n && b ≤ n && ab ≤ a && ab ≤ b && a + b ≤ n + ab

def Cell.ok (c : Cell) : Bool :=
  let hits := c.accept + c.reject
  intersection 12 c.accept c.reject c.paired &&
  hits + c.inverted == 12 + c.paired &&
  c.changed ≤ 12 && hits ≤ 12 + c.changed && 12 ≤ hits + c.changed &&
  (hits + c.changed) % 2 == 0 &&
  2*c.audit ≤ c.paired && c.paired ≤ 6+c.audit && 2*c.audit ≤ c.changed &&
  c.cleanLoc ≤ 12 && intersection 12 c.reject c.badLoc c.jointBad &&
  c.joint ≤ c.audit && 2*c.joint ≤ c.cleanLoc && 2*c.joint ≤ c.jointBad &&
  c.audit + c.cleanLoc + c.badLoc ≤ 24 + c.joint &&
  intersection 6 c.endReject c.endLoc c.endJoint

structure Roles where
  binary : Nat
  location : Nat
  copy : Nat
  audits : Nat
  joints : Nat
  transfer : Nat

def total (cs : List Cell) (f : Cell → Nat) := (cs.map f).sum

def consistent (r : Roles) (cs : List Cell) (matrix : List (List Nat)) : Bool :=
  let diag := fun (i : Nat) => matrix[i]![i]!
  let sumPos := fun i => total ((List.range 4).map fun k => cs[3*k+i]!) Cell.badLoc
  let opportunities := (List.range 12).flatMap fun i =>
    ((List.range 12).filter fun j => i < j && distinct i j).map
      (fun j => min cs[i]!.joint cs[j]!.joint)
  cs.length == 12 && cs.all Cell.ok &&
  intersection 6 r.binary r.location r.copy &&
  r.transfer ≤ r.joints && r.joints ≤ r.audits && r.audits ≤ 6 &&
  r.audits ≤ total cs Cell.audit && r.joints + r.transfer ≤ total cs Cell.joint &&
  r.transfer ≤ opportunities.sum &&
  cs.all (fun c => c.joint ≤ r.joints && c.audit ≤ r.audits) &&
  matrix.all (fun row => row.length == 5) &&
  matrix.map List.sum == [144,48,48,48,72] &&
  diag 0 == total cs Cell.cleanLoc && diag 4 == total cs Cell.endLoc &&
  diag 1 == sumPos 0 && diag 2 == sumPos 1 && diag 3 == sumPos 2

def supported (r : Roles) : Bool := r.transfer > 0

end Integrity

namespace Integrity

-- Post hoc diagnostic only. Check empirical independence without division:
-- total * cell = row total * column total, for each of the 25 cells.
def factors (matrix : List (List Nat)) : Bool :=
  let n := (matrix.map List.sum).sum
  matrix.all fun row => (List.range 5).all fun j =>
    n * row[j]! == row.sum * (matrix.map (fun r => r[j]!)).sum

end Integrity
