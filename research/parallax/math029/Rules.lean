import Transport
namespace Joint
open Transport Routing
abbrev Axis := Nat × Nat × List Int
abbrev PairRule := Nat × Nat × Nat × Nat × Nat × List (Int × Int × Int)
abbrev Rule := List (List Nat) × List Axis × Option PairRule

def mult (i : Nat) := if i == 1 || i == 2 then 3 else 1
def atK (a : List Nat) (k : Nat) := a[k]?.getD 0
def feasible (n : Nat) (x : Int) : Bool :=
  x.natAbs ≤ n && x.natAbs%2 == n%2

/-- The common sign reversal on the two selected axes projects to
    the parity of their requested total. All allowed powers of
    that parity are tested, including possible order-13 terms. -/
def moments (g : List (List Nat)) (direct : List Axis) (p : PairRule) : Bool :=
  let (i,j,_,_,den,obs) := p
  let a := g.headD []
  let offset := (direct.map fun (k,_,_) => (6+k)*atK a k).sum
  let d := atK a i + atK a j
  (List.range (d+3)).all fun r =>
    (List.range (d+3-r)).all fun s =>
      if (r+s)%2 != d%2 || offset+(6+i)*r+(6+j)*s > 80 then true else
        let found := g.any fun b => atK b i == r && atK b j == s
        let goal := if found then den * mult i ^ r * mult j ^ s else 0
        (obs.map fun (x,y,w) => w*x^r*y^s).sum == (goal : Int)

def validRule (rule : Rule) : Bool :=
  let (g,axes,pair) := rule
  let a := g.headD []
  let cols := axes.map Prod.fst
  let total := (axes.map fun e => e.2.1).sum
  !g.isEmpty && (g.all fun b => b.length == 4 && b.sum == 11) &&
    (axes.all fun (k,n,xs) =>
      k < 4 && n ≥ atK a k && xs.length == atK a k + 1 &&
      xs.eraseDups.length == xs.length && xs.all (feasible n) &&
      g.all fun b => atK b k == atK a k) &&
    match pair with
    | none => total == 441 && g.length == 1 && cols.length == 4 &&
        cols.eraseDups.length == 4
    | some p =>
      let (i,j,n,m,den,obs) := p
      i < j && j < 4 && axes.length == 2 && (i::j::cols).eraseDups.length == 4 &&
      total+n+m == 441 && den > 0 &&
      (g.all fun b => atK b i ≤ n && atK b j ≤ m) &&
      (obs.all fun (x,y,_) => feasible n x && feasible m y) &&
      moments g axes p

def budgetCost (rule : Rule) : Nat :=
  let (g,axes,pair) := rule
  let a := g.headD []
  let direct := times (axes.map fun (k,_,xs) => mult k ^ atK a k * norm xs)
  let both := match pair with
    | none => 1
    | some (_,_,_,_,den,obs) => (obs.map fun e => e.2.2.natAbs).sum * 10^80 / den + 1
  fall 11 * direct * both

def allProfiles (lo hi : Nat) :=
  (List.range 12).flatMap fun a =>
    (List.range (12-a)).flatMap fun b =>
      ((List.range (12-a-b)).map fun c => [a,b,c,11-a-b-c]).filter fun r =>
        lo ≤ weight r && weight r ≤ hi

def cover (rules : List Rule) (lo hi : Nat) : Bool :=
  let g := rules.flatMap Prod.fst
  let expected := allProfiles lo hi
  g.length == expected.length && expected.all fun a => g.contains a

end Joint
