import Rows

namespace Routing

def value (terms : List Term) (u v t : Int) : Int :=
  (terms.map fun (i,j,k,c) => c*u^i*v^j*t^k).sum

def denominator : Nat := 441^21*10^8

theorem sign_failure :
    value candidate 316 45 311 < 0 ∧ 1000*(value candidate 316 45 311).natAbs < 998*denominator := by
  decide +kernel

theorem cubic_peak : (value cubic 226 (-37) 123).natAbs < denominator := by
  decide +kernel

/-- Independent executable replay. Fold by positive decoded sum, then
    iterate the low signed sum and the low population. -/
def replay (terms : List Term) (peak : Nat) : IO Unit := do
  let mut seen := 0
  for j in [:221] do
    let s : Int := 2*j+1
    for h in [:442] do
      let u : Int := (h:Int)+j-220
      let v := s-u
      let mut col : Array Int := Array.replicate 7 0
      for (a,b,k,c) in terms do
        col := col.set! k (col[k]! + c*u^a*v^b)
      let a := col[6]!
      let b := col[5]!
      let c := col[4]!
      let d := col[3]!
      let e := col[2]!
      let f := col[1]!
      let g := col[0]!
      for m in [u.natAbs:442-v.natAbs:2] do
        let t := 2*(m:Int)-441
        let y := (((((a*t+b)*t+c)*t+d)*t+e)*t+f)*t+g
        if y.natAbs > peak then throw <| IO.userError s!"bound failed at {u},{v},{t}"
        seen := seen+1
  if 2*seen != 14489644 then throw <| IO.userError "wrong domain size"
  IO.println s!"Verified {2*seen} aggregate states by reversal."

end Routing
#print axioms Routing.sign_failure
#print axioms Routing.cubic_peak
open Routing
#eval replay candidate (value candidate 316 45 311).natAbs
#eval replay cubic (value cubic 226 (-37) 123).natAbs
