import Std
namespace Routing

-- The two equally likely states remain indistinguishable until evidence
-- separates them. A single bit guess earns -2 in expectation.
def reward (world answer : Nat) : Int :=
  if answer == 2 then 0 else if world == answer then 6 else -10

theorem unresolved (a : Fin 3) :
    reward 0 a.val + reward 1 a.val ≤ 0 ∧
    (reward 0 a.val + reward 1 a.val = 0 ↔ a.val = 2) := by
  revert a
  decide

theorem signal_bound (u v : Fin 3) :
    reward 0 u.val + reward 1 v.val ≤ 12 := by
  revert u v
  decide

theorem buy_if_informative (price : Int) (low : 0 < price) (high : price < 6) :
    6 - price > 0 ∧ 0 - price < 0 := by omega

theorem cheaper_source (cheap dear : Int) (h : cheap < dear) :
    6 - cheap > 6 - dear := by omega

def purchased (world separates price : Nat) : Int :=
  (if world != 2 || separates == 1 then 6 else 0) - Int.ofNat price

def best (vs : List Int) := vs.foldl max 0

def summary (world : Nat) (vs : List Int) (flags fees : List Nat)
    (noAsk : Bool) (act x y : Nat) : List Int :=
  let val := vs[act]?.getD 0
  let fee := Int.ofNat (fees[act]?.getD 0)
  let a := reward (if world == 2 then 0 else world) x
  let b := reward (if world == 2 then 1 else world) y
  let optimum := best (if noAsk then vs.eraseIdx 1 else vs)
  let count := fun (k : Int) => Int.ofNat ([a,b].count k)
  [val,(a+b)/2-fee,fee,if val == optimum then 1 else 0] ++
    ((List.range 5).map fun i => if i == act then (1 : Int) else 0) ++
    [count 6,count (-10),count 0,if flags[act]?.getD 1 == 0 then 1 else 0]

def row (word : String) : List Int :=
  match word.toList.map (fun c => c.toNat - '0'.toNat) with
  | [w,g,a,l,r,p,q,s,u,x,y,v,b,c,t,e,f,n,h,i] =>
    let self : Int := if w == 2 then -2 else reward w g
    let vs := [self,purchased w a p,purchased w l q,purchased w r s,0]
    let eval := summary w vs [1,a,l,r,1] [0,p,q,s,0]
    vs ++ [best vs] ++ eval false u x y ++ eval false v b c ++
      eval false t e f ++ eval true n h i
  | _ => []

def score (words : String) : List Int :=
  (words.splitOn " ").foldl (fun acc word => List.zipWith (· + ·) acc (row word))
    (List.replicate 58 0)
end Routing
