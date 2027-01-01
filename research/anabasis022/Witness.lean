import Init

namespace Endogenous.Example

/-- Low bit first. The archive is listed numerically, not in event order. -/
def bag : List Nat := [0, 1, 3, 13, 21, 23]
def bits : List Nat := [0,1,2,3,4]
def core (r x : Nat) := x &&& (31 - 2^r)

def adjacent (r x y : Nat) : Bool :=
  let d := core r x ^^^ core r y
  d == 1 || d == 2 || d == 4 || d == 8 || d == 16

/-- Try every starting point and every unused adjacent snapshot. -/
def orders (r : Nat) : Nat → List Nat → List Nat → List (List Nat)
  | 0, _, rev => [rev.reverse]
  | k+1, rest, rev =>
    rest.flatMap fun y =>
      if rev.isEmpty || adjacent r (rev.headD 0) y then
        orders r k (rest.erase y) (y :: rev)
      else []

def localPaths (xs : List Nat) : List (Nat × List Nat) :=
  bits.flatMap fun r =>
    if (xs.map (core r)).eraseDups.length == xs.length then
      (orders r xs.length xs []).map (fun p => (r,p))
    else []

def bit (j x : Nat) := (x / 2^j) % 2

def laws (r : Nat) (path : List Nat) : List (Nat × Nat × Nat × Bool) :=
  bits.flatMap fun s =>
    if s == r then [] else
    [0,1].flatMap fun inv =>
      [false,true].flatMap fun lag =>
        let pairs := path.zip (if lag then path.drop 1 else path)
        if pairs.all (fun (x,y) => bit r y == (bit s x + inv) % 2) then
          [(r,s,inv,lag)]
        else []

def forward : List Nat := [0,1,3,23,21,13]

set_option maxRecDepth 4096
set_option maxHeartbeats 2000000

/-- All five possible choices of register were tried. -/
theorem bothWays : localPaths bag = [(4,forward), (4,forward.reverse)] := by decide

/-- The sole law copies bit 1 into bit 4 one event later. -/
theorem onlyOne :
    (localPaths bag).flatMap (fun (r,p) => (laws r p).map (fun law => (p,law))) =
      [(forward,(4,1,0,true))] := by
  rw [bothWays]
  decide

end Endogenous.Example

#print axioms Endogenous.Example.bothWays
#print axioms Endogenous.Example.onlyOne
