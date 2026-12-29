
namespace Ladder

-- Public profiles are counts in increasing binary order, copy first.
abbrev Counts := List Nat

def profile (n : Nat) : Bits := [16,8,4,2,1].map fun m => (n &&& m) == m

def count (h : Counts) (f : Bits → Bool) : Nat :=
  ((List.range 32).filter fun i => f (profile i)).foldl (fun n i => n+h[i]!) 0

def alone (h : Counts) := (List.range 5).map fun i => count h (·[i]!)
def throughStep (h : Counts) :=
  (List.range 5).map fun i => count h (fun b => (b.take (i+1)).all id)
def violations (h : Counts) := count h (fun b => !contiguous b)
def coverage (h : Counts) := ((alone h).drop 1).foldl min 6
def verdict (h : Counts) := outcome (violations h) (coverage h)
def transferred (h : Counts) := count h (fun b => b[3]! && b[4]!)
def rate (w n : Nat) := if n == 0 then none else some (w,n)

theorem undefined (w n : Nat) : rate w n = none ↔ n = 0 := by simp [rate]

theorem allCodes : ((List.range 32).all fun i => code (profile i) == i) = true := by decide

-- Every order violation has an adjacent witness among five steps.
theorem adjacent (a b c d e : Bool) : contiguous [a,b,c,d,e] = false ↔
    (a = false ∧ b = true) ∨ (b = false ∧ c = true) ∨
    (c = false ∧ d = true) ∨ (d = false ∧ e = true) := by
  cases a <;> cases b <;> cases c <;> cases d <;> cases e <;> decide

-- On opposite keys one changed answer pair earns two hits or none.
-- With equal keys, it earns exactly one. Both imply aggregate checks.
theorem pairBalance (a b u v : Bool) :
    (a == u).toNat + (b == v).toNat +
      ((a != b) == (u != v)).toNat =
    1 + 2 * ((a == u) && (b == v)).toNat := by
  cases a <;> cases b <;> cases u <;> cases v <;> decide

def consistent (hits switches wins pairs : Nat) (control : Bool) : Bool :=
  switches ≤ pairs && wins ≤ pairs && 2*wins ≤ hits && hits ≤ pairs+wins &&
  hits + (if control then pairs-switches else switches) == pairs+2*wins

end Ladder
