/- MATH-027. All integer tests use kernel reduction. The grouped moment
   formula is independent of the Python distinguished-factor recurrence. -/
namespace Routing

def parts : Nat → Nat → Nat
  | 0, a => if a = 0 then 1 else 0
  | _+1, 0 => 0
  | r+1, a+1 => (a+1)^2 * parts r (a+1) + (2*a+1) * parts r a

def fall : Nat → Nat
  | 0 => 1
  | n+1 => (441-n)*fall n

/-- Moments of the remaining fair signs plus a fixed offset. -/
def shifted (n d : Int) : Nat → Int
  | 0 => 1
  | 1 => d
  | 2 => d^2+n
  | 3 => d^3+3*d*n
  | 4 => d^4+6*d^2*n+(3*n^2-2*n)
  | 5 => d^5+10*d^3*n+5*d*(3*n^2-2*n)
  | _ => d^6+15*d^4*n+15*d^2*(3*n^2-2*n)+(15*n^3-30*n^2+16*n)

/-- 128 times E[U^i V^j T^k] for i+j ≤ 14, k ≤ 6. -/
def moment (i j k : Nat) : Int :=
  if i%2 + j%2 != 0 then 0 else
    ((List.range (i/2+1)).map fun a =>
      ((List.range (j/2+1)).map fun b =>
        (↑(parts (i/2) a * parts (j/2) b * fall (a+b) * 2^(7-a-b)) : Int)
          * shifted (441-a-b : Nat) ((a : Int)-b) k).sum).sum

abbrev Term := Nat × Nat × Nat × Int
abbrev Node := Int × Int × Int × Int

def target : Int := 717489279500469609785855639286984203836335563803753019 * 10^8

def witness (p : List Term) : Bool :=
  (p.all fun (i,j,k,c) => c != 0 && (i+j)%2 == 1 && k ≤ 6 &&
    i+j+k ≤ 12 && i+j ≤ 11 && 7*i+9*j+12*k ≤ 89) &&
  (p.any fun (i,j,k,_) => i == 5 && j == 6 && k == 0) &&
  ([0,1].all fun r : Nat =>
    (p.map fun (i,j,k,c) => c * moment (i+r) (j+1-r) k).sum ==
      64 * 441 * target)

def admissible (p : Node) : Bool :=
  let (u,v,t,_) := p
  [441+t+2*u,441+t-2*u,441-t+2*v,441-t-2*v].all fun n =>
    n ≥ 0 && n%4 == 0

def terms (cap count : Nat) : List (Nat × Nat × Nat) :=
  (List.range (cap/7+1)).flatMap fun i =>
    (List.range (cap/9+1)).flatMap fun j =>
      ((List.range (count+1)).filter fun k =>
        (i+j)%2 == 1 && 7*i+9*j+12*k ≤ cap).map fun k => (i,j,k)

def residual (nodes : List Node) (lam : Int) (t : Nat × Nat × Nat) : Bool :=
  let (i,j,k) := t
  let u := moment (i+1) j k
  let v := moment i (j+1) k
  let obs := (nodes.map fun (x,y,z,c) => c*x^i*y^j*z^k).sum
  i+j+k ≤ 12 && k ≤ 6 &&
    ((u+v)*10^100 - lam*(u-v) - 128*obs).natAbs < 128*10^40

def normCheck (nodes : List Node) : Bool :=
  nodes.all admissible &&
  100 * (nodes.map fun (_,_,_,c) => c.natAbs).sum < 926 * 10^100

end Routing
