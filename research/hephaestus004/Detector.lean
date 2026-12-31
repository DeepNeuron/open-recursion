import Witness

namespace Detector
open Invention
open Witness (step toggle)
set_option maxRecDepth 8192
set_option maxHeartbeats 8000000

structure Design where
  route : List (Nat × Nat)
  lastSite : Nat
  lastRow : Nat

def base : Design := ⟨[(3,7),(4,7),(1,4),(5,4),(2,1),(3,1)],7,76⟩
def strong : Design := ⟨[(2,6),(4,6),(1,4),(5,4),(2,1),(3,1)],6,42⟩
def panel (d : Design) := 9 + toggle d.lastSite
def readout (d : Design) (y : Nat) := d.route.foldl step y &&& panel d
def offset (d : Design) (s : Nat) :=
  parity 7 (toggle s) + 8 * parity 25 (toggle s) +
  toggle d.lastSite * parity d.lastRow (toggle s)
def expected (d : Design) (s b : Nat) :=
  offset d s ^^^ (if b = 0 then 0 else panel d)
def accept (d : Design) (s z : Nat) : Bool :=
  s != 0 && (z == expected d s 0 || z == expected d s 1)

def syndromes := [1,2,3,4,5,6,7]
def clean (d : Design) : Prop :=
  (∀ s ∈ syndromes, expected d s 0 ≠ expected d s 1) ∧
  (∀ a ∈ obs single, syn a ∈ syndromes ∧ readout d a = expected d (syn a) 0) ∧
  (∀ b ∈ obs doubles, syn b ∈ syndromes ∧ readout d b = expected d (syn b) 1)

theorem accurate : clean base ∧ clean strong := by
  unfold clean
  decide +kernel

-- Every read flip and each nonempty post-gate flip, propagated
-- through the suffix by Witness.linear_tail. Zero means no record change.
def shifts (d : Design) :=
  [1,8,toggle d.lastSite] ++ (List.range d.route.length).flatMap fun i =>
    let g := d.route[i]!
    let c := toggle g.1
    let t := toggle g.2
    [t,c,t ||| c].map fun e => (d.route.drop (i+1)).foldl step e &&& panel d

def rejects (d : Design) (ds dz : Nat) : Bool :=
  syndromes.all fun s => [0,1].all fun b =>
    !(accept d (s ^^^ ds) (expected d s b ^^^ dz))

def detects (d : Design) (errors : List Nat) : Bool :=
  ((shifts d).eraseDups.all fun z => z == 0 || rejects d 0 z) &&
  errors.all fun e => rejects d e 0

theorem flagged :
    detects base [1,2,4] = true ∧ detects strong [1,2,3,4,5,6] = true ∧
    (shifts base).count 0 = 3 ∧ (shifts strong).count 0 = 3 ∧
    price (panel base) + base.route.length + 3 = 16 ∧
    price (panel strong) + strong.route.length + 3 = 17 := by decide +kernel

-- Above budget, a clean A with syndrome 1 can impersonate a clean B.
theorem aliasing :
    expected base 1 0 = expected base (1 ^^^ 6) 1 ∧
    expected strong 1 0 = expected strong (1 ^^^ 7) 1 := by decide +kernel

-- A single W fault on gate one is visible, but a concurrent middle
-- syndrome bit flip turns it into the exact clean pair at sites 1,2.
def firstFault := strong.route.tail.foldl step
  (step 1 strong.route.head! ^^^ (toggle 2 ||| toggle 6)) &&& panel strong

theorem joint :
    1 ∈ obs single ∧ 3 ∈ obs doubles ∧
    accept strong (syn 1) firstFault = false ∧
    (syn 1 ^^^ 2, firstFault) = (syn 3, readout strong 3) := by decide +kernel

-- A concurrent triple can flip all votes at the first touch of the
-- shared site. Also exclude a source change that preserves unanimity.
def lines := [7,25,42,52,76,82,97]
def triples := lines.flatMap fun a => (lines.filter (a < ·)).flatMap fun b =>
  (lines.filter (b < ·)).map fun c => [a,b,c]

def eligible (ds : List Nat) (rs : List Nat) : Bool :=
  (rs.foldl (· &&& ·) 127 == 0) && ds.all fun e =>
    let n := rs.countP fun m => (m &&& toggle e) != 0
    n != 0 && n != 3

def robust := triples.filter (eligible [1,2,3,4,5,6])
theorem catalogue :
    triples.length = 35 ∧ (triples.filter (eligible [1,2,4])).length = 16 ∧
    robust = [[7,25,42],[7,25,52],[7,42,52],[25,42,52]] := by decide +kernel

-- A first write needs a site used by exactly one row. Each row must
-- contain a target. No cheapest panel can meet both conditions.
theorem costFloor :
    (masks.filter fun p => wt p == 3 && price p ≤ 7) = [11,73] ∧
    (∀ rs ∈ robust, ∀ p ∈ [11,73],
      (rs.all fun m => m &&& p != 0) = true →
      (sites.any fun i => p.testBit i && (rs.countP fun m => m.testBit i) == 1) = false) := by
  decide +kernel

#print axioms accurate
#print axioms flagged
#print axioms aliasing
#print axioms joint
#print axioms catalogue
#print axioms costFloor
end Detector
