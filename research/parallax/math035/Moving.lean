import Inputs
namespace Moving
open Inputs
set_option maxRecDepth 50000
set_option maxHeartbeats 300000000

abbrev V := List Int
def dist (p q : V) := ((p.zip q).map fun (a,b) => (a-b).natAbs).sum
def cell (i : Nat) :=
  ((grid[i/21]?.getD [])[i%21]?).getD ([],[])
def pt (i : Nat) := (cell i).1
def star (i : Nat) := (stars.find? fun s => s.1 == i).getD (i,pt i,[],[])
def alt (i : Nat) := (cell i).2
def rim (i : Nat) := (star i).2.2.1 ++ (star i).2.2.2
def occupied := pool.flatMap fun i => i :: rim i

def localCheck (s : Nat × V × List Nat × List Nat) : Bool :=
  let (i,a,u,v) := s
  let p := pt i
  let ns := (u ++ v)
  i < 441 && alt i == a && a.length == 5 && u.length == 3 && v.length == 3 &&
    ns.eraseDups.length == 6 && (ns.all fun j => j < 441) &&
    dist p a == 3 && (u.all fun j => dist p (pt j) == 1) &&
    (v.all fun j => dist a (pt j) == 1) &&
    ((u.zip v).all fun (j,k) => List.zipWith (· + ·) (pt j) (pt k) == List.zipWith (· + ·) p a)

theorem centers :
    grid.length = 21 ∧ (grid.all fun row => row.length == 21 &&
      row.all fun p => p.1.length == 5) = true ∧
    stars.length = 189 ∧ (stars.map Prod.fst).eraseDups.length = 189 ∧
    stars.all localCheck = true ∧ pool.length = 41 ∧
    occupied.eraseDups.length = 287 ∧ 440 ∉ occupied ∧
    routes.length = 4 ∧ (routes.map Prod.fst).eraseDups.length = 4 ∧
    (routes.all fun (i,j,k) => pool.contains i &&
      (star i).2.2.1.contains j && (star i).2.2.2.contains k) = true ∧
    25 ≤ dist (pt 351) (pt 440) ∧ 25 ≤ dist (alt 351) (pt 440) := by decide +kernel

def candidates (allCenters : Bool) (i : Nat) :=
  if (if allCenters then !(alt i).isEmpty else pool.contains i)
    then [pt i,alt i] else [pt i]

def valid (wideMode : Bool) (r : Nat) (e : Nat × Nat) :=
  let (i,j) := e
  i < j && j < 441 &&
    (candidates wideMode i).all fun p => (candidates wideMode j).all fun q => r ≤ dist p q

-- Each pair joins fixed rim vertices of successive hexagons.
def path : List Nat := [351,186,123,41,58,92,76,153,303]
def links : List (Nat × Nat) :=
  [(318,254),(138,103),(103,65),(40,66),(67,82),(106,93),(99,145),(205,265)]

theorem bridge :
    path.length = 9 ∧ path.eraseDups.length = 9 ∧ path.head? = some 351 ∧
    path.getLast? = some 303 ∧ path.all pool.contains = true ∧ links.length = 8 ∧
    (((path.zip path.tail).zip links).all fun ((i,j),(x,y)) =>
      (rim i).contains x && (rim j).contains y && dist (pt x) (pt y) == 1) = true ∧
    valid false 23 (303,351) = true := by decide +kernel

-- Index zero is clamped. All other cells copy their previous upstream neighbor.
def tick (s : Nat → Bool) : Nat → Bool
  | 0 => s 0
  | i+1 => s i

def evolve (s : Nat → Bool) : Nat → Nat → Bool
  | 0 => s
  | t+1 => tick (evolve s t)

theorem transport (s : Nat → Bool) (t i : Nat) :
    evolve s t i = s (i-t) := by
  induction t generalizing i with
  | zero => rfl
  | succ t ih =>
    cases i with
    | zero => simp only [evolve, tick, ih, Nat.zero_sub]
    | succ i => simp only [evolve, tick, ih, Nat.succ_sub_succ_eq_sub]

theorem delivery (s : Nat → Bool) :
    evolve s 8 8 = s 0 ∧ evolve s 7 8 = s 1 := by
  exact ⟨transport s 8 8, transport s 7 8⟩

def disjointBits : Nat → List Nat → Bool
  | _, [] => true
  | mask, x::xs =>
    let b := 1 <<< x
    (mask &&& b == 0) && disjointBits (mask ||| b) xs

def distinct (xs : List Nat) := disjointBits 0 xs
def matching (w : Bool) (r : Nat) (row : List (Nat × Nat)) : Bool :=
  distinct (row.flatMap fun e => [e.1,e.2]) && row.all (valid w r)

def totals (rows : List (List (Nat × Nat))) (count total : Nat) :=
  rows.length == count && rows.flatten.length == total &&
  distinct (rows.flatten.map fun e => 441*e.1+e.2)

theorem range24 : totals far 4 372 = true := by decide +kernel
theorem range23 : totals near 16 1699 = true ∧
    (near.head?.getD []).length = 118 := by decide +kernel
theorem unrestrictedPool : totals wide 11 1135 = true := by decide +kernel

-- Bound kernel memory by reducing each matching separately.
theorem far0 : matching false 24 (far[0]?.getD []) = true := by decide +kernel
theorem far1 : matching false 24 (far[1]?.getD []) = true := by decide +kernel
theorem far2 : matching false 24 (far[2]?.getD []) = true := by decide +kernel
theorem far3 : matching false 24 (far[3]?.getD []) = true := by decide +kernel

theorem near0 : matching false 23 (near[0]?.getD []) = true := by decide +kernel
theorem near1 : matching false 23 (near[1]?.getD []) = true := by decide +kernel
theorem near2 : matching false 23 (near[2]?.getD []) = true := by decide +kernel
theorem near3 : matching false 23 (near[3]?.getD []) = true := by decide +kernel
theorem near4 : matching false 23 (near[4]?.getD []) = true := by decide +kernel
theorem near5 : matching false 23 (near[5]?.getD []) = true := by decide +kernel
theorem near6 : matching false 23 (near[6]?.getD []) = true := by decide +kernel
theorem near7 : matching false 23 (near[7]?.getD []) = true := by decide +kernel
theorem near8 : matching false 23 (near[8]?.getD []) = true := by decide +kernel
theorem near9 : matching false 23 (near[9]?.getD []) = true := by decide +kernel
theorem near10 : matching false 23 (near[10]?.getD []) = true := by decide +kernel
theorem near11 : matching false 23 (near[11]?.getD []) = true := by decide +kernel
theorem near12 : matching false 23 (near[12]?.getD []) = true := by decide +kernel
theorem near13 : matching false 23 (near[13]?.getD []) = true := by decide +kernel
theorem near14 : matching false 23 (near[14]?.getD []) = true := by decide +kernel
theorem near15 : matching false 23 (near[15]?.getD []) = true := by decide +kernel

theorem wide0 : matching true 23 (wide[0]?.getD []) = true := by decide +kernel
theorem wide1 : matching true 23 (wide[1]?.getD []) = true := by decide +kernel
theorem wide2 : matching true 23 (wide[2]?.getD []) = true := by decide +kernel
theorem wide3 : matching true 23 (wide[3]?.getD []) = true := by decide +kernel
theorem wide4 : matching true 23 (wide[4]?.getD []) = true := by decide +kernel
theorem wide5 : matching true 23 (wide[5]?.getD []) = true := by decide +kernel
theorem wide6 : matching true 23 (wide[6]?.getD []) = true := by decide +kernel
theorem wide7 : matching true 23 (wide[7]?.getD []) = true := by decide +kernel
theorem wide8 : matching true 23 (wide[8]?.getD []) = true := by decide +kernel
theorem wide9 : matching true 23 (wide[9]?.getD []) = true := by decide +kernel
theorem wide10 : matching true 23 (wide[10]?.getD []) = true := by decide +kernel

end Moving
#print axioms Moving.centers
#print axioms Moving.bridge
#print axioms Moving.transport
#print axioms Moving.delivery
#print axioms Moving.range24
#print axioms Moving.range23
#print axioms Moving.unrestrictedPool
#print axioms Moving.far0
#print axioms Moving.far1
#print axioms Moving.far2
#print axioms Moving.far3
#print axioms Moving.near0
#print axioms Moving.near1
#print axioms Moving.near2
#print axioms Moving.near3
#print axioms Moving.near4
#print axioms Moving.near5
#print axioms Moving.near6
#print axioms Moving.near7
#print axioms Moving.near8
#print axioms Moving.near9
#print axioms Moving.near10
#print axioms Moving.near11
#print axioms Moving.near12
#print axioms Moving.near13
#print axioms Moving.near14
#print axioms Moving.near15
#print axioms Moving.wide0
#print axioms Moving.wide1
#print axioms Moving.wide2
#print axioms Moving.wide3
#print axioms Moving.wide4
#print axioms Moving.wide5
#print axioms Moving.wide6
#print axioms Moving.wide7
#print axioms Moving.wide8
#print axioms Moving.wide9
#print axioms Moving.wide10
