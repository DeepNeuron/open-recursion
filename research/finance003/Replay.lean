import Discretion
open Finance003

def casesToCheck : List Mandate := Id.run do
  let mut out := []
  for k in [:3] do
    for l in [1:4] do
      for h in [l:4] do
        for c in [1:5] do
          for p in [1:3] do
            for t in [:2] do
              out := (⟨k,l,h,c,p,t⟩ : Mandate) :: out
  return out.reverse

def main : IO Unit := do
  let ms := casesToCheck
  let mut out := ByteArray.empty
  for a in ms do
    for b in ms do
      out := out.push (if check a b then 49 else 48)
  (← IO.getStdout).write out
