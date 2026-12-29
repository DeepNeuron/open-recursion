import Bounds
open EvaluatorAudit

def panel (n : Nat) : Panel :=
  (List.range 4).map fun i => (n.testBit (2*i), n.testBit (2*i+1))

def ownOnly (p : Panel) : Nat := (p.filter fun x => !x.1 && x.2).length
def otherOnly (p : Panel) : Nat := (p.filter fun x => x.1 && !x.2).length

def line (i j : Nat) : String :=
  let a := panel i
  let b := panel j
  let signed := (ownOnly b : Int) - (otherOnly b : Int)
  let errors := distance b [(false,false),(true,true),(false,false),(true,true)]
  s!"{i} {j} {discord a} {discord b} {distance a b} {errors} {signed} {ownOnly (b.drop 2)}"

def main (args : List String) : IO Unit := do
  if args == ["ranges"] then
    for i in [:256] do
      for k in [:9] do
        let possible := (List.range 5).filter fun d => decide (Window (panel i) k d)
        IO.println s!"{i} {k} {String.intercalate " " (possible.map toString)}"
  else
    for i in [:256] do
      for j in [:256] do
        IO.println (line i j)
