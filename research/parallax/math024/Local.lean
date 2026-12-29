/- Local masks use bits 0..3 for data and 4..5 for child switches.
   Weights have denominator 16. All finite checks use kernel reduction. -/
namespace Hidden

def insertBlock (b : Nat) : List Nat → List (List Nat)
  | [] => [[b]]
  | x :: xs => ((b+x) :: xs) :: (insertBlock b xs).map (x :: ·)

def partitions : Nat → List (List Nat)
  | 0 => [[]]
  | n+1 => (partitions n).flatMap (insertBlock (2^n))

def law : List (Nat × Nat) :=
  [(3,4),(12,4),(21,1),(22,1),(25,1),(26,1),(37,1),(38,1),(41,1),(42,1)]

def accepts (p : List Nat) (m : Nat) : Bool :=
  p.all fun b => (m &&& b) == 0 || (m &&& b) == b

def wires (p : List Nat) : Nat :=
  (p.filter fun b => (b &&& (b-1)) == 0).sum

def collision (p : List Nat) : Nat :=
  let w := wires p
  let keep := law.filter fun z => accepts p z.1
  (keep.map fun x => x.2 * (keep.map fun y =>
    if x.1 &&& w == y.1 &&& w then y.2 else 0).sum).sum

theorem count : (partitions 6).length = 203 := by decide +kernel
set_option maxRecDepth 8000 in
set_option maxHeartbeats 4000000 in
theorem local_bound : (partitions 6).all (fun p => collision p ≤ 64) = true := by
  decide +kernel

theorem eighth_fails : collision [3,12,48] = 64 := by decide

end Hidden
#print axioms Hidden.count
#print axioms Hidden.local_bound
#print axioms Hidden.eighth_fails

namespace Hidden

def spin (x i : Nat) : Int := if x.testBit i then -1 else 1

/-- Twice the sign output, with the two physical selectors at bits 4,5. -/
def twice (x : Nat) : Int :=
  let s := (x / 16) % 2
  let t := (x / 32) % 2
  let a := spin x s
  let b := spin x (2+t)
  let c := spin x (1-s)
  let d := spin x (3-t)
  a*c + b*d + a*d - b*c

def winners (x : Nat) : Nat := 2^((x / 16) % 2) + 2^(2+(x / 32) % 2)

def checkInput (x : Nat) : Bool :=
  let w := winners x
  let y := twice x
  (y == 2 || y == -2) && twice (x ^^^ w) == -y && twice (x ^^^ (15-w)) == -y

theorem reversal : (List.range 64).all checkInput = true := by decide +kernel

/-- Signed coefficients in quarter units. Check the expansion pointwise. -/
def coeffs : List (Nat × Int) :=
  [(3,2),(12,2),(21,1),(22,-1),(25,1),(26,-1),(37,-1),(38,-1),(41,1),(42,1)]

def expansion (x : Nat) : Int :=
  (coeffs.map fun z => z.2 *
    (((List.range 6).map fun i => spin (x &&& z.1) i).foldl (· * ·) 1)).sum

set_option maxHeartbeats 4000000 in
theorem walsh : (List.range 64).all (fun x =>
    expansion x == 2 * twice x) = true := by decide +kernel

theorem weights : (coeffs.map fun z => (z.1, z.2.natAbs^2)) = law := by decide +kernel

theorem influences : ((List.range 6).map fun i =>
    ((law.filter fun z => z.1.testBit i).map Prod.snd).sum) = [8,8,8,8,4,4] := by
  decide +kernel

end Hidden
#print axioms Hidden.reversal
#print axioms Hidden.walsh
#print axioms Hidden.influences
#print axioms Hidden.weights
