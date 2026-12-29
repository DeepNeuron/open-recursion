import Discovery

namespace Search
open Discovery

-- Which side of a conflict a bit encodes is immaterial. A change in
-- polarity must preserve whether the two sides can be distinguished.
inductive Gate where
  | conj | disj | parity
  deriving DecidableEq

def swapGate : Gate → Gate
  | .conj => .disj
  | .disj => .conj
  | .parity => .parity

def applyGate : Gate → Bool → Bool → Bool
  | .conj, a, b => a && b
  | .disj, a, b => a || b
  | .parity, a, b => xor a b

def preserves (f : Gate → Gate) (g : Gate) :=
  ∀ a b c d : Bool, (applyGate (f g) (!a) (!b) == applyGate (f g) (!c) (!d)) =
                     (applyGate g a b == applyGate g c d)

theorem transport (g : Gate) : preserves swapGate g := by
  unfold preserves
  cases g <;> decide +kernel

-- Inside this language, a universal gate substitution is forced.
theorem uniqueTransport (f : Gate → Gate) (h : ∀ g, preserves f g) :
    f = swapGate := by
  funext g
  have aux : ∀ a b : Gate, preserves (fun _ => b) a → b = swapGate a := by
    intro a b
    unfold preserves
    cases a <;> cases b <;> decide +kernel
  exact aux g (f g) (h g)

abbrev Pair := World × World
def pairs : List Pair := [
  (⟨0,0,1,0⟩, ⟨0,0,1,2⟩), (⟨0,1,0,0⟩, ⟨0,1,2,2⟩),
  (⟨0,1,0,1⟩, ⟨0,1,0,2⟩), (⟨0,1,0,1⟩, ⟨0,1,2,0⟩),
  (⟨0,1,0,1⟩, ⟨0,1,2,1⟩), (⟨0,1,0,1⟩, ⟨0,1,2,3⟩),
  (⟨0,1,1,0⟩, ⟨0,1,1,2⟩)]

theorem collisions : pairs.all (fun (a,b) => old a == old b &&
    qualifies a != qualifies b) = true := by decide +kernel

def dual (c : Clause) : Clause :=
  { c with gate := if c.gate == 'A' then 'O' else if c.gate == 'O' then 'A' else 'X' }

def switchRule (p : Program) : Program := (dual p.1, dual p.2)

def clauses : List Clause := ['A','O','X'].flatMap fun g =>
  [1,2,3].flatMap fun i => [1,2,3].map fun j => ⟨g,i,j⟩
def codes : List Program := clauses.flatMap fun a => clauses.map fun b => (a,b)

def failure (l : Layout) (flip : Bool) (p : Program) : Nat :=
  let emit := fun w =>
    let s := fresh w
    let bits : Bits := if flip then ⟨!s.x, !s.y, !s.z⟩ else s
    evaluate l bits (if linked (old w) then p.2 else p.1)
  pairs.foldr (fun (u,v) m => 2*m + if emit u == emit v then 1 else 0) 0

structure Batch where
  layout : Layout
  trials : List (Program × Program)

inductive Strategy where
  | uniform | allFinal | learned | inverted | frozen | mapped
  deriving BEq

def reversed (s : Strategy) := s == .inverted || s == .frozen || s == .mapped

def sameShape (a b : Clause) :=
  (a.gate == b.gate) && ((a.i == a.j) == (b.i == b.j))

def weight (s : Strategy) (pool winners : List Program) (p : Program) : Nat :=
  let q := if s == .mapped then switchRule p else p
  let part := fun (proj : Program → Clause) =>
    let hits := fun (xs : List Program) => xs.countP fun e => sameShape (proj e) (proj q)
    if s == .allFinal then pool.length + winners.length * hits pool
    else 1 + hits winners
  if s == .uniform || s == .inverted then 1 else part Prod.fst * part Prod.snd

-- Exact nonnegative fractions. Denominators come from positive live mass.
abbrev Q := Nat × Nat
def reduce (n d : Nat) : Q := (n / n.gcd d, d / n.gcd d)
def addQ (a b : Q) : Q := reduce (a.1*b.2 + b.1*a.2) (a.2*b.2)
def sumQ (xs : List Q) : Q := xs.foldl addQ (0,1)
def less (a b : Q) := decide (a.1*b.2 < b.1*a.2)

-- Positions encode the seven examples. Choose the smallest surviving
-- unweighted set. Strict comparison keeps the first canonical tie.
def teach (sizes : Array Nat) (m bad : Nat) : Nat :=
  ([1,2,4,8,16,32,64] : List Nat).foldl (fun best bit =>
    let more := m ||| bit
    if (bad &&& bit) != 0 && sizes[more]! < sizes[best]! then more else best) m

abbrev Mass := List (Nat × Nat)

-- Group all eligible failures by next memory. Return all three horizons
-- at once, using a single subtree for all strings leading to a given lesson.
def curve (sizes : Array Nat) (mass : Mass) (m : Nat) : Nat → List Q
  | 0 => []
  | fuel+1 =>
    let live := mass.filter fun (bad,_) => (bad &&& m) == 0
    let total := live.foldl (fun t r => t+r.2) 0
    let wins := live.foldl (fun t r => if r.1 == 0 then t+r.2 else t) 0
    let children := if fuel == 0 then [] else
      let steps := live.filterMap fun (bad,w) =>
        if bad == 0 then none else some (teach sizes m bad, w)
      (steps.map Prod.fst).eraseDups.map fun next =>
        let w := steps.foldl (fun a r => if r.1 == next then a+r.2 else a) 0
        (w, curve sizes mass next fuel)
    (wins,total) :: (List.range fuel).map fun i =>
      (children.map fun (w,ps) =>
        let p := ps[i]!
        reduce (w*p.1) (total*p.2)).foldl addQ (wins,total)

def equalsQ (a b : Q) : Bool :=
  a.2 != 0 && b.2 != 0 && a.1*b.2 == b.1*a.2

def runBatch (b : Batch) (s : Strategy) (pool winners : List Program) : List (List Q) :=
  let fail := failure b.layout (reversed s)
  let mass := codes.map fun p => (fail p, weight s pool winners p)
  let sizes := ((List.range 128).map fun m =>
    mass.countP fun r => (r.1 &&& m) == 0).toArray
  b.trials.map fun (start,_) =>
    let bad := fail (if reversed s then switchRule start else start)
    if bad == 0 then [] else curve sizes mass (teach sizes 0 bad) 3

def replay (data : List Batch) (s : Strategy) : List (List Q) :=
  data.zipIdx.flatMap fun (b,i) =>
    let outside := data.zipIdx.filter fun (_,j) => j / 2 != i / 2
    let finals := outside.flatMap fun (x,_) => x.trials.map fun (_,p) =>
      (p, failure x.layout false p)
    let pool := finals.map Prod.fst
    let winners := (finals.filter fun t => t.2 == 0).map Prod.fst
    if pool.length == 24 then runBatch b s pool winners else []

def agrees (xs ys : List (List Q)) : Bool :=
  xs.length == 36 && ys.length == 36 && (xs.zip ys).all fun (as',bs) =>
    as'.length == 3 && bs.length == 3 && (as'.zip bs).all fun (a,b) => equalsQ a b

def atThree (xs : List (List Q)) : Q := sumQ (xs.map fun ps => ps[2]!)

def beats (xs ys : List (List Q)) : Bool :=
  (List.range 3).all fun i =>
    less (atThree ((ys.drop (12*i)).take 12)) (atThree ((xs.drop (12*i)).take 12))

end Search
