import Ring
open Inheritance

def sitePair (n : Nat) : Grid :=
  (⟨(n/5)%5, Nat.mod_lt _ (by decide)⟩, ⟨n%5, Nat.mod_lt _ (by decide)⟩)

def visit : Nat → Nat → List Grid → Nat → Bool → Bool → IO Unit
  | 0, _, _, mask, narrowOK, wideOK =>
    IO.println s!"{mask} {narrowOK.toNat} {wideOK.toNat}"
  | d+1, start, seen, mask, narrowOK, wideOK => do
    for n in [start:25-d] do
      let t := sitePair n
      visit d (n+1) (t::seen) (mask + 2^n)
        (narrowOK && seen.all fun u => !clash false u t)
        (wideOK && seen.all fun u => !clash true u t)

def main : IO Unit := do
  for n in [1:6] do visit n 0 [] 0 true true
