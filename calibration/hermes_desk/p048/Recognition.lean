import Init

namespace Recognition

-- A valid witness must follow each transition and finish at the requested goal.
def valid (start goal : Nat) : List (Nat → Nat) → List Nat → Bool
  | [], [] => start == goal
  | f :: fs, x :: xs => f start == x && valid x goal fs xs
  | _, _ => false

theorem sound (a b : Nat) (fs : List (Nat → Nat)) (xs : List Nat)
    (h : valid a b fs xs = true) : fs.foldl (fun x f => f x) a = b := by
  induction fs generalizing a xs with
  | nil => cases xs <;> simp_all [valid]
  | cons f fs ih =>
    cases xs with
    | nil => simp [valid] at h
    | cons x xs =>
      simp [valid] at h
      simp [h.1, ih x xs h.2]

theorem impossible (a b : Nat) (fs : List (Nat → Nat))
    (h : fs.foldl (fun x f => f x) a ≠ b) (xs : List Nat) :
    valid a b fs xs = false := by
  cases he : valid a b fs xs with
  | false => rfl
  | true => exact (h (sound a b fs xs he)).elim

-- A threshold straddle wins the ranking. The converse fails even with no tie.
def right (y n : Nat) : Bool := y < 2 && 2 ≤ n
theorem strictWin (y n : Nat) (h : right y n) : y < n := by
  simp [right] at h
  omega
example : 0 < 1 ∧ right 0 1 = false := by decide

-- Swapping goals between two starts defeats every goal-only score.
theorem goalOnly (a b : Nat) : ¬ (right a b ∧ right b a) := by
  intro h
  exact Nat.lt_asymm (strictWin _ _ h.1) (strictWin _ _ h.2)

theorem startOnly (a : Nat) : ¬ right a a := by
  intro h
  exact Nat.lt_irrefl _ (strictWin _ _ h)

-- The overlap bound behind the motivating observation on #270.
theorem lowerBound (wins solved overlap : Nat) (h : overlap ≤ solved) :
    wins - solved ≤ wins - overlap := by omega
example (overlap : Nat) (h : overlap ≤ 30) : 320 ≤ 350 - overlap :=
  lowerBound 350 30 overlap h

def lane (c : Char) := c.toNat - 'A'.toNat
def decode (s : String) := s.toList.map lane
def layer (s : String) (x : Nat) := (decode s)[x]!
def add := List.zipWith (· + ·) (α := Nat) (β := Nat)

structure Pair where
  hits : Nat
  yes : Nat
  no : Nat

def Pair.counts (p : Pair) : List Nat :=
  let y := p.yes
  let n := p.no
  [1, (decide (y < n)).toNat, (y == n).toNat, (decide (n < y)).toNat,
   (decide (y < 2)).toNat, (decide (2 ≤ n)).toNat, (right y n).toNat, (right n y).toNat]

def score (word : String) : List Nat :=
  let parts := word.splitOn "/"
  let fs := (parts[0]!.splitOn ",").map layer
  let starts := decode parts[1]!
  let ratings := parts[2]!.toList.map (fun c => c.toNat - '0'.toNat)
  let paths := (parts[3]!.splitOn ",").map decode
  let goal := fun (i : Nat) => fs.foldl (fun x f => f x) starts[i]!
  let pair := fun (i : Nat) =>
    let idx := if goal i < goal (1-i) then 0 else 1
    let ok := fun j => valid starts[i]! (goal i) fs (paths[2*i+j]! ++ [goal i])
    Pair.mk ((ok 0).toNat + (ok 1).toNat) ratings[2*i+idx]! ratings[2*i+(1-idx)]!
  let a := pair 0
  let b := pair 1
  let cell := fun (p : Pair) k => if p.hits == k then p.counts else List.replicate 8 0
  let both := fun k => add (cell a k) (cell b k)
  let totals := add a.counts b.counts
  let block := [1, (totals[6]! == 2).toNat, (totals[7]! == 2).toNat, totals[1]!, totals[3]!]
  (List.range 3).flatMap both ++ block ++
    (if a.hits + b.hits == 0 then block else List.replicate 5 0)

def audit (data : String) : List Nat :=
  (data.splitOn " ").foldl (fun acc word => add acc (score word)) (List.replicate 34 0)

end Recognition
