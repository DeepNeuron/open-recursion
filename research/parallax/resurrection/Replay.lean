import Purpose

namespace Replay
structure Sample where
  a : Nat
  b : Nat
  u : Nat
  v : Nat
  m : Array Int
  deriving Inhabited

/-- Generate coefficients by the denominator recurrence, not by amplitudes
    raised to powers or four-cell differencing. -/
def build (a b u v : Nat) : Sample := Id.run do
  let mut m : Array Int := #[Int.ofNat u - v, Int.ofNat (a*u) - b*v]
  for i in [0:4] do
    m := m.push (Int.ofNat (a+b) * m[i+1]! - Int.ofNat (a*b) * m[i]!)
  return ⟨a,b,u,v,m⟩

def samples : Array Sample := Id.run do
  let mut all := #[]
  for a in [1:7] do
    for b in [1:7] do
      if a != b then
        for u in [1:7] do
          for v in [1:7] do
            all := all.push (build a b u v)
  return all

def common (x y : Sample) : Nat := Id.run do
  for k in [0:4] do
    if x.m[k]! != y.m[k]! then return k
  return 4

def finite (x : Sample) (j : Nat) : Nat :=
  let left := x.u * x.b^4 * 2^(j*(60/x.b))
  let right := x.v * x.a^4 * 2^(j*(60/x.a))
  if left == right then 2 else
    (decide (left < right) == decide (x.a < x.b)).toNat

def emit (all : Array Sample) : IO Unit := do
  for i in [0:all.size] do
    let x := all[i]!
    let mut codes := ""
    for j in [i+1:all.size] do
      let y := all[j]!
      let offset := if decide (x.a < x.b) == decide (y.a < y.b) then 0 else 5
      codes := codes.push (Char.ofNat (48 + offset + common x y))
    let fields := [x.a,x.b,x.u,x.v].map toString ++ x.m.toList.map toString ++
      [1,2,3].map (fun j => toString (finite x j)) ++ [if codes.isEmpty then "-" else codes]
    IO.println (String.intercalate " " fields)
end Replay

def main : IO Unit := Replay.emit Replay.samples
