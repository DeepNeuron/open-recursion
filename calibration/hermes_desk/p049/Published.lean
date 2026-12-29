
namespace Release
-- Each paired response contributes to one of 16 patterns. Bits 3..0
-- mark successes in native, reworded, water and archive settings.
abbrev Hist := List Nat
def count (h : Hist) (mask : Nat) :=
  (List.range 16).foldl (fun a i =>
    if i &&& mask == mask then a + h[i]! else a) 0

def qualified (h : Hist) := count h 12
def both (h : Hist) := count h 15

structure Summary where
  patterns : Hist
  hits : List Nat
  control : List Nat
  overlap : List Nat
  stableControl : Nat
  allControl : Nat
  stableDirections : Nat
  allDirections : Nat

-- Necessary conditions only. The public margins cannot recover private rows.
def fits (s : Summary) (n : Nat) (identify : Bool) :=
  let h := s.patterns
  let a := qualified h
  let b := both h
  h.length == 16 && s.hits.length == 4 && s.control.length == 4 &&
  s.overlap.length == 3 && count h 0 == n &&
  ((List.range 4).all fun i =>
    let p := count h (8 >>> i)
    let t := s.hits[i]!
    2*p ≤ t && t ≤ n+p && s.control[i]! ≤ (if identify then 0 else n)) &&
  ((List.range 3).all fun i =>
    let t := s.overlap[i]!
    let p := count h (8 + (4 >>> i))
    2*p ≤ t && t ≤ n+p && t ≤ min s.hits[0]! s.hits[i+1]! &&
    s.hits[0]! + s.hits[i+1]! ≤ 2*n + t) &&
  s.stableControl ≤ a && s.allControl ≤ min s.stableControl b &&
  s.stableControl ≤ min s.control[0]! s.control[1]! &&
  s.allControl ≤ min s.control[2]! s.control[3]! &&
  2*s.stableDirections ≤ a && a ≤ n/2 + s.stableDirections &&
  2*s.allDirections ≤ b && b ≤ n/2 + s.allDirections &&
  s.allDirections ≤ s.stableDirections

inductive Verdict where | inconclusive | supports | refutes
  deriving DecidableEq

def outcome (minTask eligible wins : Nat) :=
  if minTask < 2 then Verdict.inconclusive
  else if 2*wins > eligible then Verdict.supports else Verdict.refutes

-- No denominator yields no fraction. Keep ratios exact.
def fraction (wins eligible : Nat) : Option (Nat × Nat) :=
  if eligible = 0 then none else some (wins, eligible)

theorem undefined_iff (wins n : Nat) : fraction wins n = none ↔ n = 0 := by
  simp [fraction]

theorem coverage_first (m n w : Nat) (h : m < 2) :
    outcome m n w = .inconclusive := by simp [outcome,h]

theorem tie_insufficient (m n w : Nat) (h : 2 ≤ m) (e : 2*w = n) :
    outcome m n w = .refutes := by simp [outcome, e, Nat.not_lt_of_ge h]

-- Conservation of the eligible set into four destinations.
theorem partition (h : Hist) : qualified h =
    h[12]! + h[13]! + h[14]! + h[15]! := by
  simp [qualified, count, show List.range 16 =
    [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15] by decide]

theorem bounded (h : Hist) : both h ≤ qualified h := by
  rw [partition]
  have eq : both h = h[15]! := by
    simp [both, count, show List.range 16 =
      [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15] by decide]
  rw [eq]
  omega
end Release

namespace Diagnostic
-- With opposite gold bits, unchanged guesses earn one hit. Changed
-- guesses earn either two or zero. The identity also holds after pooling.
structure Pair where
  left : Bool
  right : Bool
  gold : Bool

def hits (p : Pair) :=
  (p.left == p.gold).toNat + (p.right == !p.gold).toNat

def changed (p : Pair) := (p.left != p.right).toNat
def win (p : Pair) := ((p.left == p.gold) && (p.right == !p.gold)).toNat

theorem unit (p : Pair) : hits p + changed p = 1 + 2 * win p := by
  rcases p with ⟨l,r,g⟩
  cases l <;> cases r <;> cases g <;> decide

theorem balance (xs : List Pair) :
    (xs.map hits).sum + (xs.map changed).sum =
    xs.length + 2 * (xs.map win).sum := by
  induction xs with
  | nil => rfl
  | cons a xs ih =>
    simp only [List.map_cons, List.sum_cons, List.length_cons]
    have := unit a
    omega

theorem fixed_within_pair (xs : List Pair)
    (h : (xs.map hits).sum = xs.length) (z : (xs.map win).sum = 0) :
    (xs.map changed).sum = 0 := by
  have := balance xs
  omega
end Diagnostic
