import PatchData
namespace Colors
set_option maxRecDepth 30000
set_option maxHeartbeats 100000000

/-- Monic character recurrence. The processor supplies no character values. -/
def monic (n : Nat) (s : Int) : Nat → Int × Int
  | 0 => (1,0)
  | j+1 =>
    let (p,q) := monic n s j
    (s*p - (j:Int)*(n+1-j : Nat)*q,p)

def integrate (n : Nat) (w : List (Int × Int)) (j : Nat) : Int :=
  (w.map fun (x,c) => c * (monic n x j).1).sum

def exact (n d : Nat) (w : List (Int × Int)) : Bool :=
  d > 0 && w.all (fun (x,_) => x.natAbs ≤ n && x.natAbs%2 == n%2) &&
  [1,3,5,7,9,11].all fun j => integrate n w j == (if j == 1 then (n*d:Nat) else 0 : Int)

theorem quadrature :
    exact 350 d350 w350 = true ∧
    10^9 * (w350.map fun e => e.2.natAbs).sum < 9261709752 * d350 ∧
    4096 * (integrate 350 w350 13).natAbs <
      3*d350*((List.range 13).map fun i => 350-i).foldl Nat.mul 1 ∧
    9261709752 + 3*80 < (9261710000:Nat) ∧
    9261710 + 7519 = (9269229:Nat) := by decide +kernel

def term (s : Int) (p : Int × Int) : Int :=
  let factors : List Int := coeff.map fun q => if q.1 == p.1 then 1 else s*s-q.1*q.1
  p.2*s*factors.foldl Int.mul 1

def evalPoly (s : Int) : Int := (coeff.map (term s)).sum

theorem nextSize :
    exact 351 d351 w351 = true ∧ coeff.length = 6 ∧
    (coeff.map Prod.fst).eraseDups.length = 6 ∧ interpDen > 0 ∧
    ((List.range 176).all fun i => (evalPoly (2*(i:Int)+1)).natAbs ≤ interpDen) = true ∧
    10^6 * (w351.map fun (x,c) => c*evalPoly x).sum >
      (9269920:Int)*d351*interpDen := by decide +kernel

def dist (u v : List Int) := ((u.zip v).map fun (x,y) => (x-y).natAbs).sum

def certificate (points : List (List Int)) (pairs : List (Nat × Nat))
    (dim r n center size : Nat) : Bool :=
  let ids := pairs.flatMap fun (i,j) => [i,j]
  let pt := fun i => points[i]?.getD []
  points.length == 441 && (points.all fun v => v.length == dim) &&
    ids.eraseDups.length == 2*n && pairs.length == n &&
    (ids.all fun i => i < 441) &&
    (pairs.all fun (i,j) => r < dist (pt i) (pt j)) && center < 441 &&
    (points.filter fun v => 2*dist v (pt center) ≤ r+1).length == size

theorem patches :
    certificate penrose penrosePairs 5 23 93 penroseCenter 372 = true ∧
    certificate square squarePairs 2 27 98 squareCenter 357 = true := by decide +kernel

theorem matching (nonedges : Nat) (many : 91 ≤ nonedges)
    (available : nonedges ≤ 220) : 441-nonedges ≤ 350 := by omega

theorem implications (p s : Nat) (hp : 93 ≤ p+90) (hs : 98 ≤ s+90) :
    3 ≤ p ∧ 8 ≤ s ∧ 441-2*90 = 261 ∧ 351*350/2 = 61425 := by omega

end Colors
#print axioms Colors.quadrature
#print axioms Colors.nextSize
#print axioms Colors.patches
#print axioms Colors.matching
#print axioms Colors.implications
namespace Colors

/-- Reduce a list of indices by the sign identity x*x = 1. -/
def parity : List Nat → List Nat
  | [] => []
  | x::xs =>
    let r := parity xs
    if x ∈ r then r.erase x else x::r

theorem unchanged (xs : List Nat) (h : xs.Nodup) : parity xs = xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    have hx := List.nodup_cons.mp h
    simp [parity, ih hx.2, hx.1]

/-- Aggregate coefficients, including coincidences of supports after coloring. -/
def mass (d : Nat) (terms : List (List Nat × Int)) :=
  (terms.map fun (s,w) => if s.length = d then w else 0).sum

def identify (c : Nat → Nat) (terms : List (List Nat × Int)) :=
  terms.map fun (s,w) => (parity (s.map c),w)

theorem transport (c : Nat → Nat) (terms : List (List Nat × Int))
    (hc : ∀ t ∈ terms, (t.1.map c).Nodup) (d : Nat) :
    mass d (identify c terms) = mass d terms := by
  induction terms with
  | nil => rfl
  | cons t terms ih =>
    have h := ih (fun y hy => hc y (List.mem_cons_of_mem _ hy))
    simp only [mass, identify, List.map_cons, List.sum_cons] at *
    rw [unchanged _ (hc t (List.mem_cons_self ..)), List.length_map, h]

end Colors
#print axioms Colors.transport
