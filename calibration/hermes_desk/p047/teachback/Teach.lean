
namespace Teach
open Memory

def row (s : List Char) :=
  let metrics := fun i =>
    let x := response s i 0
    let y := response s i 1
    [ (solved s i).toNat, (x == target s).toNat + (y == target s).toNat, (x != y).toNat ]
  (List.range 4).flatMap metrics ++
    [(solved s 2 && !solved s 1).toNat, (solved s 1 && !solved s 2).toNat]

def audit (data : String) := totals data (fun s => row s.toList) 14

def support (retained reset unaided : Nat) : Bool :=
  retained > reset && retained > unaided && retained > 6

theorem constant_insufficient (reset unaided : Nat) :
    support 6 reset unaided = false := by simp [support]

theorem strict_gain (r s u g l : Nat) (balance : r + l = s + g)
    (passed : support r s u = true) : l < g := by
  simp [support] at passed
  omega
end Teach
