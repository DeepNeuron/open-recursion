import Development
open Development

def bits (n k : Nat) : List Bool :=
  (List.range n).reverse.map fun i => k.testBit i

def main : IO Unit := do
  for n in [:7] do
    for i in [:2^n] do
      let s := bits n i
      for w in [:3] do
        for z in ([-2,-1,0,1,2] : List Int) do
          let key := s!"{n},{i},{w},{z}"
          for j in [:2^n] do
            IO.println s!"{key},{j},{gap z w s (bits n j)}"
          let lo := center z w s - n
          let hi := center z w s + n
          let kind := if lo > 0 then "A" else if hi < 0 then "B"
                      else if lo < 0 && hi > 0 then "both" else "boundary"
          IO.println s!"{key},range,{lo},{hi},{kind}"
