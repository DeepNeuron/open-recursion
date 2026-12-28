import Panel
open Inquiry.Panel

def main : IO Unit := do
  for i in [:16] do
    for j in [:16] do
      for k in [:16] do
        for l in [:16] do
          let a := Question.mk i j
          let b := Question.mk k l
          let codes := (row a b ++ row b a).map fun z => if z then "1" else "0"
          IO.println s!"{i} {j} {k} {l} {String.intercalate " " codes}"
