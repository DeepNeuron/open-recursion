import Panel
open DiffusionEvidence.Panel

def label : Option Nat → String
  | none => "X"
  | some n => toString n

def main : IO Unit := do
  for i in [:16] do
    for j in [:16] do
      for k in [:16] do
        let row := String.intercalate " " ((costs [i,j,k]).map label)
        IO.println s!"{i} {j} {k} {row}"
