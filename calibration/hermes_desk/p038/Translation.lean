import Std

namespace Translate

abbrev Key := List Nat
abbrev Task := Bool × Key
abbrev Pair := Nat × Nat

-- A key orders the target labels K, L, M (0, 1, 2) by source gate.
def keys : List Key := [[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]]
def tasks : List Task := [false,true].flatMap fun b => keys.map fun k => (b,k)
def probes : List Pair := [(0,1),(1,3)]
def held : List Pair := [(0,2),(0,3),(1,2),(2,3)]
def pairs := probes ++ held

def signal (g x : Nat) : Bool :=
  let a := x.testBit 1
  let b := x.testBit 0
  if g == 0 then a && b else if g == 1 then a || b else xor a b

def splitBit (g : Nat) (inv : Bool) (p : Pair) : Bool :=
  let f := fun x => signal g (if inv then 3-x else x)
  f p.1 != f p.2

def observed (t : Task) (label : Nat) (p : Pair) :=
  splitBit (t.2.idxOf label) t.1 p

def fits (t : Task) (ps : List Pair) (k : Key) : Bool :=
  [0,1,2].all fun g => ps.all fun p =>
    splitBit g false p == observed t k[g]! p

def compatible (t : Task) (ps : List Pair) := keys.filter (fits t ps)

-- No single binary probe distinguishes all three functions. For this
-- pair of probes the unique compatible mapping also generalizes.
theorem minimal : tasks.all (fun t =>
    (compatible t []).length == 6 &&
    pairs.all (fun p => (compatible t [p]).length > 1) &&
    (compatible t (probes.take 1)).length == 2 &&
    (compatible t probes).length == 1 &&
    compatible t probes == compatible t pairs) = true := by
  native_decide

def indistinguishable (t u : Task) : Bool :=
  [0,1,2].all fun label => pairs.all fun p => observed t label p == observed u label p

-- Even observing every comparison leaves one explanation of each polarity.
theorem ambiguity : tasks.all (fun t =>
    let same := tasks.filter (indistinguishable t)
    same.length == 2 && same.any (fun u => t.1 != u.1 && t.2 != u.2 &&
      compatible t pairs == compatible u pairs)) = true := by
  native_decide

-- Rows are ordered by hidden task, then by the six fixed roles.
def valid (rows : List (List Key)) : Bool :=
  rows.length == 12 && rows.all fun row =>
    row.length == 6 && row.all fun k => keys.contains k

def count (rows : List (List Key)) : Nat :=
  ((tasks.zip rows).map fun (t,row) => row.countP (fits t pairs)).sum

def blind (k : Key) : Nat := tasks.countP fun t => fits t pairs k

theorem balanced : keys.all (fun k => blind k == 2) = true := by
  native_decide

end Translate
