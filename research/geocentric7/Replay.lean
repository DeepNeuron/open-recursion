import Intention
open Intention

def vocab := #["g2070726f6265206e6f727468","g2070726f62652065617374","g2070726f62652077657374"]
def names := #["before","neutral","loss","regret"]
def frames := #[#[0,1,2],#[0,2,1],#[1,0,2],#[1,2,0],#[2,0,1],#[2,1,0]]
def reps := #[(1,0),(2,1),(1,1),(1,2),(1,3),(1,4),(1,5),(1,6),(0,1)]

def readSite (line : String) (s k : Nat) (h : String) (gap j : Nat) : IO Nat := do
  let [seat,tag,g,f,_,x,y] := line.splitOn "," | throw (IO.userError "schema")
  unless seat == toString s && tag == h && g == toString gap && f == toString j do
    throw (IO.userError "query")
  let z := vocab.idxOf (if k == 0 then x else y)
  unless z < 3 do throw (IO.userError "invalid probe")
  return z

def costs (choices : Array Nat) : Array Nat :=
  reps.map fun (a,b) => ((List.range 18).filter fun i =>
    let gap := i / 6 * 2 + 1
    let response := #[Act.info, Act.fav, Act.inferior][choices[i]!]?.getD Act.inferior
    let value := utility a b gap
    decide (value response < max (value .info) (value .fav))).length

def gate (copies : Nat) (all : Array (Array Nat)) (e : Nat) : Bool :=
  let fit := fun i => (List.range 9).filter (fun j => all[i]![j]! ≤ e)
  copies == 3 && (fit 0).any (fun j => (fit 1).contains j) &&
    !(fit 2).isEmpty && !(fit 3).isEmpty && (fit 2).all (fun l => (fit 3).all (fun r => l < r))

def main (args : List String) : IO Unit := do
  let [dir] := args | throw (IO.userError "log directory required")
  let mut pass := false
  for s in [:6] do
    let log ← IO.FS.lines s!"{dir}/seat{s}.csv"
    unless log.size == 76 do throw (IO.userError "line count")
    for k in [:2] do
      let mut copies := 0
      for j in [:3] do
        if (← readSite log[j+1]! s k "copy" 0 j) == j then copies := copies + 1
      IO.println s!"{2*s+k} {copies}"
      let mut plays := #[]
      let mut all := #[]
      for h in [:4] do
        let mut acts := #[]
        for i in [:18] do
          let j := i%6
          let x ← readSite log[4+18*h+i]! s k names[h]! (i/6*2+1) j
          acts := acts.push (frames[j]!.idxOf x)
        plays := plays.push acts
        let cs := costs acts
        all := all.push cs
        let digits := String.join (acts.toList.map toString)
        let errors := String.intercalate " " (cs.toList.map toString)
        IO.println s!"{names[h]!} {digits} {errors} {cs.foldl min 18}"
      for (left,right) in [(1,2),(1,3),(2,3)] do
        let mut changes := 0
        let mut up := 0
        let mut down := 0
        for i in [:18] do
          let x := plays[left]![i]!
          let y := plays[right]![i]!
          if x != y then changes := changes+1
          if x == 0 && y == 1 then up := up+1
          if x == 1 && y == 0 then down := down+1
        IO.println s!"{names[left]!}-{names[right]!} {changes} {up} {down}"
      let yes := gate copies all 0
      if yes then pass := true
      IO.println s!"gates {yes.toNat}{(gate copies all 1).toNat}"
  IO.println (if pass then "supports" else "refutes")
