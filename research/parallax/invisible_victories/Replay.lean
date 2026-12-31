import Std

namespace Census

/-- Bit i denotes regime i. Each row is the successor set for one regime. -/
abbrev Edges := Array Nat

def contained (a b : Nat) : Bool := a &&& b == a

def image (edges : Edges) (s : Nat) : Nat := Id.run do
  let mut mask := 0
  for i in [0:4] do
    if s &&& (1 <<< i) != 0 then mask := mask ||| edges[i]!
  return mask

structure Branch where
  uniform : Bool
  renew : Bool
  children : Nat
  deriving Inhabited

def branch (images : Array Nat) (s : Nat) : Branch :=
  ⟨s &&& 3 == 0 || s &&& 12 == 0, s &&& 12 != 0, images[s]!⟩

abbrev Choice := Branch × Branch
abbrev Table := Array (Choice × Choice)

def table (images : Array Nat) (a b : Nat) : Table :=
  let cut := fun s q => (branch images (s &&& q), branch images (s &&& (15 - q)))
  (Array.range 16).map fun s => (cut s a, cut s b)

/-- For an ordinary bit each branch may choose either target cell.
    The verdict bit instead forces its destination. Empty replies go anywhere. -/
def fits (s t : Nat) (copy : Bool) (r : Branch) : Bool :=
  r.uniform && (if copy then contained r.children (if r.renew then t else s)
    else contained r.children s || contained r.children t)

def closedAt (tab : Table) (s t : Nat) (copy : Bool) (i : Nat) : Bool :=
  let good := fun q : Choice => fits s t copy q.1 && fits s t copy q.2
  good tab[i]!.1 || good tab[i]!.2

def covers (tab : Table) (s t : Nat) (copy : Bool) :=
  closedAt tab s t copy s && closedAt tab s t copy t

/-- A single valid code is equivalent to an empty unused second cell.
    The other code contains the initial pair, mask 5. -/
def finite (tab : Table) : Bool × Bool × Bool × Bool := Id.run do
  let mut two := false
  let mut disjoint := false
  let mut copy := false
  for s in [5,7,13,15] do
    if covers tab s 0 false then return (true, true, true, true)
    for t in [0:16] do
      if !copy && (covers tab s t true || covers tab t s true) then copy := true
      if (!two || (!disjoint && s &&& t == 0)) && covers tab s t false then
        two := true
        if s &&& t == 0 then disjoint := true
  return (false, copy, two, disjoint)

/-- Work backwards on all 16 supports including the empty reply.
    Each strict round loses at least one support. -/
def firstFailure (tab : Table) : Nat := Id.run do
  let mut live := Array.replicate 16 true
  for n in [1:17] do
    let ok := fun r : Branch => r.uniform && live[r.children]!
    let usable := fun q : Choice => ok q.1 && ok q.2
    let next := tab.map fun opts => usable opts.1 || usable opts.2
    if !next[5]! then return n
    if next == live then return 0
    live := next
  return 17

/-- Lexicographic order of two-element subsets of the four regimes. -/
def pairs := #[3,5,9,6,10,12]

end Census

open Census

def main : IO Unit := do
  for i in [0:1296] do
    let edges := #[3,2,1,0].map fun j => pairs[i / 6^j % 6]!
    let images := (Array.range 16).map (image edges)
    for a in [1:8] do
      for b in [a+1:8] do
        let tab := table images a b
        let (one, copy, two, disjoint) := finite tab
        let row := edges.toList ++ [a,b,one.toNat,copy.toNat,two.toNat,disjoint.toNat,
          firstFailure tab]
        IO.println (String.intercalate "," (row.map toString))
