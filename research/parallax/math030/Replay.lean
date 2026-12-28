import Lean.Data.Json

/- Executable certificate replay. This program does not use Python or generated Lean.
   It uses falling factorials, monic character polynomials and integer division. -/
open Lean

namespace Mediation
abbrev Vec := List Nat
def dot (v g : Vec) := (g.map fun i => v[i]!).sum
def coords : Vec := [0,1,2,3]
def unit : Int := 10^48

def orders (h : Nat) : List Vec :=
  (List.range (h+1)).flatMap fun a =>
    (List.range (h+1-a)).flatMap fun b =>
      ((List.range (h+1-a-b)).map fun c => [a,b,c,h-a-b-c]).filter fun v =>
        6*h+v[1]!+2*v[2]!+3*v[3]! ≤ 80

def fall (n r : Nat) : Int :=
  (List.range r).foldl (fun w i => w * ((n-i : Nat) : Int)) 1

def basis (a n : Vec) : Array Int := Id.run do
  let k := a[1]!+2*a[2]!+3*a[3]!
  let j := (80-6*a.sum-k)/4
  if j == 0 then return #[1]
  let m := coords.map fun i => Int.ofNat n[i]! - Int.ofNat a[i]!
  let z := fun i : Nat => (3:Int)-2*i
  let d := fun i : Nat => if i == 0 || i == 3 then (3:Int) else -1
  let power := fun t : Nat => (coords.map fun i => m[i]!*(z i)^t).sum
  let r := power 1
  if j == 1 then return #[1,r]
  let same := (coords.map fun i => m[i]!*d i).sum
  let two := (r*r-power 2)/2
  if j == 2 then return #[1,r,same,two]
  let triple := m[0]!-m[1]!+m[2]!-m[3]!
  let mixed := (coords.map fun i => m[i]!*d i*(r-z i)).sum
  let three := (r^3-3*r*power 2+2*power 3)/6
  return #[1,r,same,two,triple,mixed,three]

def target (a : Vec) : Int :=
  if a.sum != 11 || a[1]!+2*a[2]!+3*a[3]! < 3 then 0 else
  unit * fall 441 11 * 3^(a[1]!+a[2]!) /
    (1024*8^11 * a.foldl (fun w i => w * fall i i) 1)

def legal (n : Nat) (x : Int) : Bool := x.natAbs ≤ n && n%2 == x.natAbs%2

/-- r! times the character sum of order r, for r from 0 to 13. -/
def monic (n : Nat) (x : Int) : Array Int := Id.run do
  let mut a := #[1,x]
  for k in [1:13] do
    a := a.push (x*a[k]! - (k:Int)*((n:Int)+1-k)*a[k-1]!)
  return a

abbrev Dist := Array Int × Nat

def direct (n : Nat) (xs : List Int) : Except String Dist := do
  unless !xs.isEmpty && xs.eraseDups.length == xs.length && xs.all (legal n) do
    throw "invalid direct grid"
  let ds := xs.map fun x => xs.foldl (fun z y => if x == y then z else z*(x-y)) (1:Int)
  let multiple := ds.foldl (fun m d => Nat.lcm m d.natAbs) 1
  let pairs := (xs.zip ds).map fun (x,d) => (monic n x,(multiple:Int)/d)
  return (((List.range 14).map fun i => (pairs.map fun (p,w) => w*p[i]!).sum).toArray,
          (pairs.map fun t => t.2.natAbs).sum)

def joint (n m : Nat) (pts : List (List Int)) : Except String Dist := do
  let mut vals : Array Int := Array.replicate 196 0
  let mut den := 0
  for p in pts do
    unless p.length == 3 && legal n p[0]! && legal m p[1]! do throw "bad pair"
    let x := monic n p[0]!
    let y := monic m p[1]!
    den := den + p[2]!.natAbs
    for i in [0:14] do
      for j in [0:14-i] do
        let k := 14*i+j
        vals := vals.set! k (vals[k]! + p[2]!*x[i]!*y[j]!)
  unless den > 0 do throw "zero norm"
  return (vals,den)

structure Rule where
  w : Int
  n : Vec
  flips : Nat
  groups : List Vec
  sizes : Vec
  grids : List Dist
  pair : Option Dist

def parse (line : String) : Except String Rule := do
  let .arr arr ← Json.parse line | throw "row expected"
  unless arr.size == 6 do throw "bad row length"
  let w : Int ← fromJson? arr[0]!
  let n : Vec ← fromJson? arr[1]!
  let f : Nat ← fromJson? arr[2]!
  let groups : List Vec ← fromJson? arr[3]!
  let xs : List (List Int) ← fromJson? arr[4]!
  let pts : List (List Int) ← fromJson? arr[5]!
  unless n.length == 4 && n.sum == 441 && f < 16 &&
    groups.flatten.mergeSort == coords && groups.all (fun v => !v.isEmpty) &&
    groups.length == xs.length + (if pts.isEmpty then 0 else 2) do throw "invalid partition"
  let sizes := groups.map (dot n)
  let charts ← (sizes.zip xs).mapM fun (m,g) => direct m g
  let p ← if pts.isEmpty then pure none else do
    let z ← joint sizes[xs.length]! sizes[xs.length+1]! pts
    pure (some z)
  return ⟨w,n,f,groups,sizes,charts,p⟩

def response (r : Rule) (a : Vec) : Int := Id.run do
  let mut u := r.w
  for i in coords do
    if r.n[i]! < a[i]! then return 0
    let flip := r.flips.testBit i && a[i]!%2 == 1
    u := (if flip then -u else u) * fall r.n[i]! a[i]! / fall a[i]! a[i]!
  let mut den : Int := 1
  let b := r.groups.map (dot a)
  for j in [0:r.grids.length] do
    let (v,d) := r.grids[j]!
    u := u * v[b[j]!]!
    if u == 0 then return 0
    den := den * d
  if let some (v,d) := r.pair then
    let h := r.grids.length
    u := u * v[14*b[h]!+b[h+1]!]!
    den := den*d
  for (m,t) in r.sizes.zip b do den := den * fall m t
  return u / den

def replay (paths : List String) : IO Unit := do
  let low := [1,3,5,7,9].flatMap orders
  let high := (orders 11 ++ orders 13).toArray
  let mut acc := high.map fun a => (basis a a).mapIdx fun i _ =>
    if i == 0 then -target a else (0:Int)
  let mut total := 0
  let mut mass := 0
  let mut lost := 0
  for path in paths do
    for line in (← IO.FS.lines path) do
      let r ← IO.ofExcept (parse line)
      total := total + 1
      mass := mass + r.w.natAbs
      for a in low do lost := lost + (response r a).natAbs
      for i in [0:high.size] do
        let a := high[i]!
        let z := response r a
        if z != 0 then
          let v := basis a r.n
          acc := acc.set! i (acc[i]!.mapIdx fun j x => x + z*v[j]!)
  let err := (acc.toList.flatMap fun v => v.toList.map Int.natAbs).sum
  IO.println s!"{total} rows, {low.length} lower profiles, {high.size} upper profiles"
  IO.println s!"Scaled norm {mass}, lower residual {lost}, upper residual {err}"
  unless total == 269 && low.length == 419 && high.size == 144 &&
    (acc.map Array.size).toList.sum == 269 && mass < 509*10^45 &&
    lost+err < 10^30 do throw (IO.userError "certificate rejected")
  IO.println "Exact integer replay passed."
end Mediation

def main (args : List String) := Mediation.replay args
