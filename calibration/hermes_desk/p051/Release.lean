
namespace Conditional.Release
abbrev Hist := List Nat
def total (h : Hist) (f : Nat → Nat) :=
  (List.range h.length).foldl (fun acc i => acc + h[i]! * f i) 0

def flag (n mask : Nat) := (n &&& mask) == mask
def count (h : Hist) (mask : Nat) := total h (fun i => (flag i mask).toNat)
def wins (h : Hist) := total h (fun i => (flag i 16 && !flag i 4).toNat)
def losses (h : Hist) := total h (fun i => (flag i 4 && !flag i 16).toNat)
def verdict (h : Hist) := result (wins h) (losses h)
def ratio (w n : Nat) : Option (Nat × Nat) := if n == 0 then none else some (w,n)

theorem missing (w n : Nat) : ratio w n = none ↔ n = 0 := by simp [ratio]

def row (k : Nat) :=
  let a := flag k 8
  let b := flag k 4
  let c := flag k 2
  let d := flag k 1
  [(!a).toNat + (!b).toNat + c.toNat + d.toNat,
   (a != c).toNat + (b != d).toNat,
   (a != b).toNat + (c != d).toNat,
   (!a && c).toNat + (!b && d).toNat]

def margins (h : Hist) := (List.range 4).map (fun i => total h (fun j => (row j)[i]!))

theorem balance : ((List.range 16).all fun k =>
    (row k)[0]! + (row k)[1]! == 2 + 2 * (row k)[3]!) = true := by decide

end Conditional.Release

namespace Conditional.Release
-- A left-slot policy passes every left-target row and never uses the cue.
theorem fixedLeft (x y : Bool) :
    x = pick false x y ∧ (x = pick true x y ↔ x = y) := by
  exact ⟨rfl, Iff.rfl⟩

-- A correct left table and no cue response on unequal inputs force
-- both right-target mistakes there, regardless of the equal-input rows.
theorem unchangedCue (left right : Bool → Bool → Bool)
    (ok : ∀ x y, left x y = pick false x y)
    (same : ∀ x y, x ≠ y → right x y = left x y)
    (x y : Bool) (h : x ≠ y) : right x y ≠ pick true x y := by
  rw [same x y h, ok]
  exact h

def ones (h : Hist) := total h (fun k => [1,2,4,8].countP (flag k))
def constants (h : Hist) := h[0]! + h[15]!
end Conditional.Release
