import Carryover
import Clock
import Reversals
import Pairing

namespace Replay

def output (row : List Nat) := IO.println (String.intercalate " " (row.map toString))

def encode (x y : Bool) := if x == y then 0 else if y then 1 else 2

def policies : IO Unit := do
  for id in [0:65536] do
    let mut diag := 0
    let mut s0 := 0
    let mut s1 := 0
    let mut e0 := 0
    let mut e1 := 0
    let mut nonadd := 0
    for q in [0:4] do
      let a := id.testBit (4*q)
      let b := id.testBit (4*q+1)
      let c := id.testBit (4*q+2)
      let d := id.testBit (4*q+3)
      let weight := 4^q
      diag := diag + weight * encode a d
      s0 := s0 + weight * encode a b
      s1 := s1 + weight * encode c d
      e0 := e0 + weight * encode a c
      e1 := e1 + weight * encode b d
      if a.toNat + d.toNat != b.toNat + c.toNat then
        nonadd := nonadd + 2^q
    output [id,diag,s0,s1,e0,e1,nonadd]

def partialTables : IO Unit := do
  for n in [0:81] do
    let mut free := 0
    let mut forced := 0
    for i in [0:4] do
      match (n / 3^i) % 3 with
      | 0 => free := free + 2^i
      | 2 => forced := forced + 2^i
      | _ => pure ()
    let mut mask := 0
    for k in [0:16] do
      if (k &&& free) == k then mask := mask + 2^(forced+k)
    output [n,mask]

def pop (x n : Nat) := ((List.range n).filter fun i => x.testBit i).length

def traces : IO Unit := do
  for t in [1:9] do
    for k in [0:2^t] do
      let flips := pop (k ^^^ (k >>> 1)) t
      let up := flips / 2
      let stable := if k == 0 then t else t - (Nat.log2 k + 1)
      output [k,t,flips,up,flips-up,pop k t,stable]

def parityMask (lo hi : Nat) := Id.run do
  let mut mask := 0
  for k in [lo:hi+1] do
    if k % 2 == lo % 2 then mask := mask + 2^k
  return mask

def gaps : IO Unit := do
  for t in [1:9] do
    for start in [0:2] do
      for code in [0:3^(t-1)] do
        let mut prev := start
        let mut tick := 0
        let mut lo := 0
        let mut hi := 0
        for i in [1:t+1] do
          let digit := if i == t then 1 else (code / 3^(i-1)) % 3
          if digit != 0 then
            let gap := i-tick
            let req := (prev != digit-1).toNat
            lo := lo + req
            hi := hi + (gap - (gap-req)%2)
            prev := digit-1
            tick := i
        output [t,start,code,lo,hi,parityMask lo hi]

def panels : IO Unit := do
  for n in [1:9] do
    for a in [0:n+1] do
      for b in [0:n+1] do
        let lo := Conflict.least a b
        let hi := Conflict.most n a b
        output [n,a,b,lo,hi,parityMask lo hi]

end Replay

def main : IO Unit := do
  Replay.policies
  Replay.partialTables
  Replay.traces
  Replay.gaps
  Replay.panels
