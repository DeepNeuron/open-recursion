import Std
namespace Negation

-- The binary premise matters. Unknown or non-exhaustive states are excluded.
def answer (fact negative : Bool) := fact != negative

theorem negate (b : Bool) : answer b true = !answer b false := by cases b <;> rfl

theorem doubleNegation (b : Bool) : answer (answer b true) true = b := by cases b <;> rfl

def pair (x y t : Bool) := x == t && y == !t

theorem fixedLabels (x y : Bool) : (pair x y true && pair x y false) = false := by
  cases x <;> cases y <;> decide

theorem oneHit (x t : Bool) : (x == t).toNat + (x == !t).toNat = 1 := by
  cases x <;> cases t <;> decide

-- A reader that always predicts a failed build solves six pairs but no block.
def compiles (i : Nat) : Bool := i == 2 || i == 3
example : ((List.range 8).countP fun i => pair false true (compiles i)) = 6 := by decide

def key (a i : Nat) := if a < 2 then decide (i < 4) else compiles i
def anchors (a : Nat) := if a < 2 then [0,1,2,3] else [2,3]
theorem oppositeKeys (a i : Nat) (h : i ∈ anchors a) :
    key a i = true ∧ key a (i+4) = false := by
  unfold anchors at h
  unfold key compiles
  split <;> simp_all <;> omega

abbrev Row := Array Nat
def raw (r : Row) (a i f : Nat) := r[24*a+3*i+f]!
def category (r : Row) (a i f : Nat) :=
  let x := raw r a i 0
  let y := raw r a i f
  if x > 1 || y > 1 then 4
  else if x + y == 1 then if x == (key a i).toNat then 0 else 1
  else if x == 1 then 2 else 3

def block (r : Row) (a f i : Nat) :=
  category r a i f == 0 && category r a (i+4) f == 0

def summary (r : Row) (a : Nat) :=
  let items := List.range 8
  let xs := (List.range 24).map fun j => r[24*a+j]!
  let hits := (List.range 24).countP fun j =>
    xs[j]! == (answer (key a (j/3)) (j%3 != 0)).toNat
  let triples := items.countP fun i => [1,2].all fun f => category r a i f == 0
  [xs.countP (· < 2), xs.count 1, hits, triples] ++
    [1,2].flatMap fun f =>
      let counts := [true,false].flatMap fun t =>
        let cs := (items.filter fun i => key a i == t).map fun i => category r a i f
        (List.range 5).map fun j => cs.count j
      counts ++ [(anchors a).countP (block r a f)]

def one (r : Row) :=
  let transitions := [0,3].flatMap fun a =>
    [1,2].flatMap fun f =>
      let ids := (anchors a).map fun i =>
        2*(block r a f i).toNat + (block r (a+1) f i).toNat
      (List.range 4).map fun k => ids.count k
  let x := r[120]!
  let y := r[121]!
  (List.range 5).flatMap (summary r) ++ transitions ++
    [[x,y].countP (· < 2), (x == 1).toNat + (y == 0).toNat, (x == 1 && y == 0).toNat]

def audit (s : String) :=
  (s.splitOn " ").foldl (fun acc row =>
    let r := row.toList.map (fun c => c.toNat - '0'.toNat)
    List.zipWith (· + ·) acc (one r.toArray)) (List.replicate 149 0)
end Negation
