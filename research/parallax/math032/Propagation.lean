import NetData
namespace Network
open Joint Transport Routing
set_option maxRecDepth 30000
set_option maxHeartbeats 120000000

abbrev Test := List Nat × Rule
def D : Nat := 10^9

/-- As in MATH-029, but each of the two desired powers has its own weight. -/
def moments81 (g : List (List Nat)) (w : List Nat) (direct : List Axis) (p : PairRule) : Bool :=
  let (i,j,_,_,den,obs) := p
  let a := g.headD []
  let offset := (direct.map fun (k,_,_) => (6+k)*atK a k).sum
  let d := atK a i + atK a j
  (List.range (d+3)).all fun r =>
    (List.range (d+3-r)).all fun s =>
      if (r+s)%2 != d%2 || offset+(6+i)*r+(6+j)*s > 81 then true else
        let coeff := ((g.zip w).map fun (b,v) =>
          if atK b i == r && atK b j == s then v else 0).sum
        let goal := coeff * den * mult i ^ r * mult j ^ s
        (obs.map fun (x,y,z) => z*x^r*y^s).sum == (goal : Int)

def valid (t : Test) : Bool :=
  let (w,g,axes,pair) := t
  let a := g.headD []
  let cols := axes.map Prod.fst
  let n0 := (axes.map fun e => e.2.1).sum
  w.length == g.length && w.all (· > 0) &&
    (g.all fun b => b.length == 4 && b.sum == 11 && 14 ≤ weight b && weight b ≤ 15) &&
    (axes.all fun (k,n,xs) =>
      k < 4 && n ≥ atK a k && xs.length == atK a k + 1 &&
      xs.eraseDups.length == xs.length && xs.all (feasible n) &&
      g.all fun b => atK b k == atK a k) &&
    match pair with
    | none => n0 == 441 && g.length == 1 && cols.length == 4 && cols.eraseDups.length == 4
    | some p =>
      let (i,j,n,m,den,obs) := p
      g.length == 2 && weight a == 14 && weight (g[1]?.getD []) == 15 &&
      i+1 == j && j < 4 && axes.length == 2 && (i::j::cols).eraseDups.length == 4 &&
      n0+n+m == 441 && den > 0 &&
      (g.all fun b => atK b i ≤ n && atK b j ≤ m) &&
      (obs.all fun (x,y,_) => feasible n x && feasible m y) &&
      moments81 g w axes p

def charge (t : Test) : Nat :=
  budgetCost t.2 * (if t.2.2.2.isNone then t.1.headD 0 else 1)

def incidence (t : Test) (a : List Nat) : Nat :=
  ((t.2.1.zip t.1).map fun (b,w) => if a == b then w else 0).sum

theorem balanced :
    rows.length = 38 ∧ (allProfiles 14 15).length = 41 ∧
    ((allProfiles 14 15).all fun a =>
      (rows.map fun r => incidence r a).sum == D) = true := by decide +kernel

theorem bound :
    rows.all valid = true ∧ 10^6 * (rows.map charge).sum < 516365 * D * scale ∧
    516365 + 7695 = (524060:Nat) := by decide +kernel

/-- Convert a verified weighted identity into the signed bound at any
    common integer scale, without a positivity assumption on the signal. -/
theorem signed (xs : List (Int × Nat)) (q : Int)
    (hid : (xs.map Prod.fst).sum = (D : Int)*q)
    (hc : ∀ x ∈ xs, x.1.natAbs ≤ x.2) :
    D*q.natAbs ≤ (xs.map Prod.snd).sum := by
  have h : (xs.map Prod.fst).sum.natAbs ≤ (xs.map Prod.snd).sum := by
    clear hid
    induction xs with
    | nil => simp
    | cons x xs ih =>
      simp only [List.map_cons, List.sum_cons]
      exact Nat.le_trans (Int.natAbs_add_le _ _) (Nat.add_le_add (hc x (by simp))
        (ih (fun t ht => hc t (List.mem_cons_of_mem _ ht))))
  rw [hid, Int.natAbs_mul] at h
  exact h

def atNode (i : Nat) := nodes[i]?.getD ([],0,0)
def edges := localData.map fun (i,j,_,_) => ((atNode i).1,(atNode j).1)
def matched (t : Test) : Bool :=
  t.2.2.2.isNone || edges.contains (t.2.1.headD [],t.2.1[1]?.getD [])

/-- Check the local versus global objective comparisons. Feasibility of
    the rational allocations is checked by the Python character replay. -/
theorem allocations :
    nodes.map Prod.fst = allProfiles 14 15 ∧
    (nodes.map fun n => n.2.1).sum > 516363 * 10^6 ∧
    (nodes.map fun n => n.2.2).sum > 52572 * 10^7 ∧
    localData.length = 30 ∧ rows.all matched = true ∧
    (localData.all fun (i,j,x,y) =>
      i < 41 && j < 41 && (atNode i).2.2 + (atNode j).2.2 ≤ x+y) = true :=
  by decide +kernel
end Network
#print axioms Network.balanced
#print axioms Network.bound
#print axioms Network.signed
#print axioms Network.allocations
