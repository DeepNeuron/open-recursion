import Data31

namespace Extra
open Joint Transport Routing
set_option maxRecDepth 24000
set_option maxHeartbeats 70000000

theorem budget (h k j : Nat) (odd : h%2 = 1) (hi : 11 ≤ h)
    (cap : 6*h+k+4*j ≤ 81) :
    (h = 11 ∧ k+4*j ≤ 15 ∧ (12 ≤ k → j = 0)) ∨
    (h = 13 ∧ k ≤ 3 ∧ j = 0) := by omega

/-- Bias t = 1/12. Bound all four order-thirteen Fourier coefficients
    together, then apply the five-node constants of Transport.signal. -/
theorem signal :
    10^8 * 13^39 * (1+12+12^2+12^3) < 8 * 24^39 ∧
    8658582*10^5 + 1165217*52406 + 12*8*1000 < (9269229:Nat)*10^5 ∧
    519564 + 4496 = (524060:Nat) ∧ 360471 + 163589 = (524060:Nat) :=
  by decide +kernel

/-- Joint.validRule verifies costs through 80. Test the additional
    monomials of cost exactly 81 in the parity-projected rule. -/
def valid81 (rule : Rule) : Bool :=
  validRule rule && match rule with
  | (_,_,none) => true
  | (g,axes,some (i,j,_,_,den,obs)) =>
    let a := g.headD []
    let offset := (axes.map fun (k,_,_) => (6+k)*atK a k).sum
    let d := atK a i + atK a j
    (List.range (d+3)).all fun r =>
      (List.range (d+3-r)).all fun s =>
        if (r+s)%2 != d%2 || offset+(6+i)*r+(6+j)*s != 81 then true else
          let found := g.any fun b => atK b i == r && atK b j == s
          let goal := if found then den * mult i ^ r * mult j ^ s else 0
          (obs.map fun (x,y,w) => w*x^r*y^s).sum == (goal : Int)

theorem shell :
    pairs.length = 24 ∧ cover pairs 14 15 = true ∧ pairs.all valid81 = true ∧
    10^6 * (pairs.map budgetCost).sum < 519564 * scale := by decide +kernel

theorem separate :
    singles.length = 21 ∧ cover singles 15 15 = true ∧ singles.all valid81 = true ∧
    10^6 * (singles.map budgetCost).sum < 360471 * scale := by decide +kernel

def unit : Nat := 10^14

def selected (g : List (List Nat)) : Nat :=
  ((liftData.filter fun e => g.contains e.1).map Prod.snd).sum

/-- Continuous Chebyshev capacity on the worst population for one profile. -/
def fits (e : List Nat × Nat) : Bool :=
  let (a,v) := e
  let nz := (a.filter (· != 0)).length
  v > 0 && v * 441^11 * 8^11 * 2^(nz-1) * times (a.map fun r => r^r)
    < unit * fall 11 * 11^11 * 3^(atK a 1 + atK a 2)

/-- Exact cost comparison using positive rational pairs with no rounding. -/
def addQ (a b : Nat × Nat) : Nat × Nat := (a.1*b.2+b.1*a.2,a.2*b.2)
def mulQ (a b : Nat × Nat) : Nat × Nat := (a.1*b.1,a.2*b.2)

def passes (rule : Rule) : Bool :=
  let (g,axes,pair) := rule
  let a := g.headD []
  let initial := match pair with
    | none => (1,1)
    | some (_,_,_,_,den,obs) => ((obs.map fun e => e.2.2.natAbs).sum,den)
  let (num,den) := axes.foldl (fun cost (k,_,xs) =>
    let power := mult k ^ atK a k
    let axis := xs.foldl (fun s x =>
      addQ s (power,times (xs.map fun y => if x == y then 1 else (x-y).natAbs))) (0,1)
    mulQ cost axis) initial
  selected g * 1024 * 8^11 * den < unit * fall 11 * num

theorem mixed :
    liftData.map Prod.fst = allProfiles 13 15 ∧ liftData.all fits = true ∧
    (liftData.map Prod.snd).sum = 5241*10^10 ∧
    selected (allProfiles 13 13) = 454176261931 ∧
    pairs.all passes = true := by decide +kernel

theorem failure :
    valid81 challenge = true ∧ challenge.1 = [[3,3,3,2],[3,4,2,2]] ∧
    10^6 * budgetCost challenge < 46495 * scale ∧
    49002 * unit < 10^6 * selected challenge.1 ∧
    1053 * 46495 < (1000:Nat) * 49002 := by decide +kernel

/-- No signed redistribution of the fixed total among these four profiles
    can respect both absolute bounds. Integer values use units of 10^-14. -/
theorem transferBound :
    valid81 transfer = true ∧ transfer.1 = [[2,5,2,2],[2,6,1,2]] ∧
    passes transfer = true ∧
    10^9 * budgetCost challenge < 46494842 * scale ∧
    10^9 * budgetCost transfer < 44113204 * scale ∧
    selected challenge.1 + selected transfer.1 = 9065093308976 ∧
    (46494842 + 44113204 + 42887)*10^5 < (9065093308976:Nat) := by decide +kernel

theorem redistribute (x y d : Int) (hd : 0 < d)
    (total : x + y = -9065093308976 * d)
    (hx : x.natAbs ≤ 4649484200000 * d.natAbs)
    (hy : y.natAbs ≤ 4411320400000 * d.natAbs) : False := by omega

/-- Order r has coefficient L_r / choose(441,r), L_r scaled by 10^9 here. -/
def coeff : List (Nat × Int) :=
  [(3,-168881816116),(5,860820848089),(7,-1789384853045),
   (9,1625854986880),(11,-536678400000)]

def layerOK (s : Int) : Bool :=
  let d := 441^21 * 10^8
  let base := times (coeff.map fun e => choose e.1)
  let terms := (coeff.map fun (r,v) => v * (kw s r).1 * (base / choose r : Nat)).sum
  (s*target*10^9*base + terms*d).natAbs < 10^9*base*d

theorem logical :
    536678400000*10000 = (5241:Nat)*1024*10^9 ∧
    ((List.range 221).all fun i => layerOK (2*(i:Int)+1)) = true := by decide +kernel

end Extra
#print axioms Extra.budget
#print axioms Extra.signal
#print axioms Extra.shell
#print axioms Extra.separate
#print axioms Extra.mixed
#print axioms Extra.failure
#print axioms Extra.transferBound
#print axioms Extra.redistribute
#print axioms Extra.logical
