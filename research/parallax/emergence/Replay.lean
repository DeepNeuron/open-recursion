import Std

/- Full-information comparison. Enumerate all five partitions of three
   states, in order of size. First stable partition refining both outputs
   gives the coarsest congruence. No reset query tree is used here. -/
namespace Oracle

def partitions : List (List Nat) :=
  [[0,0,0],[0,0,1],[0,1,0],[0,1,1],[0,1,2]]

def classOf (edges : List Nat) (m p : Nat) (labels : List Nat) : Bool :=
  (List.range 3).all fun i =>
    (List.range i).all fun j =>
      labels[i]! != labels[j]! ||
        (m.testBit i == m.testBit j && p.testBit i == p.testBit j &&
         labels[edges[i*2]!]! == labels[edges[j*2]!]! &&
         labels[edges[i*2+1]!]! == labels[edges[j*2+1]!]!)

def digits (xs : List Nat) := String.join (xs.map toString)

def project (hist : List Nat) (labels : List Nat) : String := Id.run do
  let mut seen : List Nat := []
  let mut out := ""
  for q in hist do
    let tag := labels[q]!
    let i := seen.idxOf tag
    if i == seen.length then seen := seen ++ [tag]
    out := out ++ toString i
  return out
end Oracle
open Oracle

def main : IO Unit := do
  for id in [0:729] do
    let edges := (List.range 6).map fun j => id / 3^(5-j) % 3
    let a := edges[0]!
    let b := edges[1]!
    let hist := [0,a,b,edges[2*a]!,edges[2*a+1]!,edges[2*b]!,edges[2*b+1]!]
    for m in [0:8] do
      let mut out := [digits edges, toString m]
      for p in [0:8] do
        let some part := partitions.find? (classOf edges m p)
          | throw (IO.userError "no congruence")
        out := out ++ [project hist part]
      -- Mask zero gives exactly the task partition. Print it also as joint zero.
      IO.println (String.intercalate " " (out.take 3 ++ (out.drop 2).take 8))
