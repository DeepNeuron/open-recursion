import Std

/- Kernel enumeration. Reflecting the word exchanges signs, so pairs
ending in B suffice. The ten words each visit A three times. -/
namespace Count

/-- Pack the seven entries as decimal digits, units first. -/
def next (f q : Nat) := f / 10^q % 10

def strength (f : Nat) : Nat :=
  let a := next f
  let b := fun q => 6 - next f (6-q)
  let qs := [b (b (b (a (a (a 3))))), b (b (a (b (a (a 3))))),
             b (a (b (b (a (a 3))))), b (b (a (a (b (a 3))))),
             b (a (b (a (b (a 3))))), b (a (a (b (b (a 3))))),
             b (b (a (a (a (b 3))))), b (a (b (a (a (b 3))))),
             b (a (a (b (a (b 3))))), b (a (a (a (b (b 3)))))]
  let lo := qs.foldl min 6
  let hi := qs.foldl max 0
  min (6-2*lo) (2*hi-6)

/-- Counts for prices 1, 3 and 5 occupy successive base-1000 digits.
Each block contains 27 tables and there are 36 blocks. No carry. -/
def score (f : Nat) :=
  let s := strength f
  if s > 5 then 1001001 else if s > 3 then 1001 else if s > 1 then 1 else 0

def block (a b c g : Nat) : Nat :=
  ([2,3,4].map fun d =>
    ([3,4,5].map fun e =>
      ([4,5,6].map fun f =>
        score (a+10*b+100*c+1000*d+10000*e+100000*f+1000000*g)).sum).sum).sum

def total (part : Nat → Nat → Nat → Nat → Nat) : Nat :=
  ([0,1].map fun a =>
    ([0,1,2].map fun b =>
      ([1,2,3].map fun c =>
        ([5,6].map fun g => part a b c g).sum).sum).sum).sum

end Count
