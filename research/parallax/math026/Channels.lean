namespace Channels

def spin (x i : Nat) : Int := if x.testBit i then -1 else 1

def flag (x : Nat) := spin x 0 * spin x 1 * spin x 2 * spin x 3

def quad (x : Nat) := 2 * (spin x 0 * spin x 1 + spin x 2 * spin x 3)

def cubic (x : Nat) :=
  spin x 4 * (spin x 0 - spin x 1) * (spin x 2 + spin x 3) -
  spin x 5 * (spin x 0 + spin x 1) * (spin x 2 - spin x 3)

def check (x : Nat) : Bool :=
  let w := 2^((x/16)%2) + 2^(2+(x/32)%2)
  let z := quad x + cubic x
  (z.natAbs == 4) && (quad x == if flag x == 1 then z else 0) &&
    (cubic x == if flag x == -1 then z else 0) &&
    [x ^^^ w, x ^^^ (15-w)].all fun y => flag y == flag x && quad y + cubic y == -z

set_option maxHeartbeats 4000000 in
theorem split : (List.range 64).all check = true := by decide +kernel

def signs : List Int := [-1, 1]
def majority (x y z : Int) := (x+y+z-x*y*z)/2
theorem grades : (signs.all fun x => signs.all fun y => signs.all fun z =>
    let d := (15-x-y-z)/2
    (d == 6 || d == 7 || d == 8 || d == 9) &&
    (majority x y z == if d ≤ 7 then 1 else -1) &&
    (if x == 1 then d ≤ 8 else 7 ≤ d)) = true := by decide +kernel

/-- Squared weight in six coordinates, in sixteenths, split by branch. -/
def profile (m : List Nat) (w : Nat) :=
  (List.range 6).map fun i => (m.filter fun x => x.testBit i).length * w

theorem marginals :
    profile [3,12] 4 = [4,4,4,4,0,0] ∧
    profile [21,22,25,26,37,38,41,42] 1 = [4,4,4,4,4,4] ∧
    ((List.range 3).map fun i =>
      ([1,2,4,7].filter fun x : Nat => x.testBit i).length) = [2,2,2] := by
  decide +kernel

end Channels
#print axioms Channels.split
#print axioms Channels.grades
#print axioms Channels.marginals
