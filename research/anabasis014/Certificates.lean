import Std
namespace Foresight

-- A response word is a natural number with bit x giving the response
-- at x. Reviewers occupy distinct bits in a second mask.
def monoWord (w : Nat) : Bool :=
  !(w.testBit 0) && (List.range 8).all fun i =>
    (List.range 8).all fun j =>
      !(i &&& j == i) || !(w.testBit i) || w.testBit j

def parityWord (d : Nat) : Nat :=
  (List.range 8).foldl (fun w x =>
    let v := d &&& x
    let high := (v.testBit 0 != v.testBit 1) != v.testBit 2
    if high then w + 2^x else w) 0

def words : List Nat :=
  ((List.range 256).filter monoWord) ++ (List.range 8).map parityWord

-- Row 2*x+b represents observing b on clamp x.
def column (reviewers : List Nat) (row : Nat) : Nat :=
  reviewers.foldr (fun w mask =>
    2*mask + if w.testBit (row/2) == (row%2 == 1) then 1 else 0) 0

def compatible (cols : List Nat) (pool : Nat) : List Nat → Nat
  | [] => pool
  | x :: xs => cols[x]! &&& compatible cols pool xs

def subsets : List Nat → List (List Nat)
  | [] => [[]]
  | x :: xs =>
    let tail := subsets xs
    tail ++ tail.map (x :: ·)

def optimum (cols : List Nat) (pool : Nat) (archive chosen : List Nat) : Bool :=
  let full := compatible cols pool archive
  let parts := subsets archive
  parts.contains chosen && (compatible cols pool chosen == full) &&
    parts.all (fun ys => ys.length >= chosen.length || compatible cols pool ys != full)

end Foresight
