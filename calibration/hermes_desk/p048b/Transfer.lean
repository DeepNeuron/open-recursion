import Std
namespace Transfer

-- The last argument is the value imposed by intervention.
def source (via x b : Bool) := if via then b else x

inductive Bank where | circuit | water | archive
  deriving DecidableEq, Repr, Inhabited

def group : Bank → Bool → Bool → Bool
  | .circuit, l, _ => l
  | .water, l, r => l || r
  | .archive, l, r => l && r

def code (k : Bank) (y : Bool) := if k == .archive then !y else y

-- Evaluate each target directly from its fine-grained state.
def target : Bank → Bool → Bool → Bool → Bool → Bool
  | .circuit, v, x, l, _ => if v then l else x
  | .water, v, x, l, r => if v then l || r else x
  | .archive, v, x, l, r => if v then !l || !r else !x

theorem inverse (k : Bank) (y : Bool) : code k (code k y) = y := by
  cases k <;> cases y <;> rfl

theorem transport (k : Bank) (v x l r : Bool) :
    target k v x l r = code k (source v x (group k l r)) := by
  cases k <;> cases v <;> cases x <;> cases l <;> cases r <;> rfl

theorem same_fiber (k : Bank) (v x l r a b : Bool)
    (h : group k l r = group k a b) : target k v x l r = target k v x a b := by
  rw [transport, h, transport]

theorem refutation_iff (k : Bank) (v x l r obs : Bool) :
    target k v x l r ≠ obs ↔ source v x (group k l r) ≠ code k obs := by
  rw [transport]
  constructor
  · intro h eq
    exact h (by rw [eq, inverse])
  · intro h eq
    exact h (by rw [← eq, inverse])

theorem separates_iff (k : Bank) (x l r : Bool) :
    target k true x l r ≠ target k false x l r ↔ group k l r ≠ x := by
  rw [transport, transport]
  cases k <;> cases x <;> cases l <;> cases r <;> decide

theorem passive_twins (k : Bank) (x : Bool) :
    target k true x x x = target k false x x x := by
  cases k <;> cases x <;> rfl

-- A split microstate falsifies the wrong aggregation law.
theorem split : group .water true false ≠ group .archive true false := by decide

def lift : Bank → Bool → Bool → Bool × Bool
  | .circuit, b, _ => (b,b)
  | .water, b, t => if t then (b,false) else (false,b)
  | .archive, b, t => if t then (b,true) else (true,b)

theorem lifts (k : Bank) (b t : Bool) :
    group k (lift k b t).1 (lift k b t).2 = b := by
  cases k <;> cases b <;> cases t <;> rfl

def atTrial (k : Bank) (v x b t : Bool) :=
  target k v x (lift k b t).1 (lift k b t).2

theorem one_informative (k : Bank) (x b : Bool) :
    (atTrial k false x b false ≠ atTrial k true x b false) ↔
    (atTrial k false (!x) b true = atTrial k true (!x) b true) := by
  cases k <;> cases x <;> cases b <;> decide

def gold (k : Bank) (v x b q : Bool) :=
  [v, atTrial k v x b false, atTrial k v (!x) b true != code k q]

def bits := [false, true]
def grid := bits.flatMap fun x => bits.flatMap fun b => bits.map fun q => (x,b,q)
def banks := [Bank.circuit, Bank.water, Bank.archive]

def balanced (k : Bank) := (grid.flatMap fun a => bits.map fun v =>
  gold k v a.1 a.2.1 a.2.2).all fun word =>
    (grid.countP fun a => gold k false a.1 a.2.1 a.2.2 == word) +
    (grid.countP fun a => gold k true a.1 a.2.1 a.2.2 == word) == 2

theorem balance : banks.all balanced = true := by native_decide

-- Once the graph is fixed, each complete answer occurs twice per seat.
-- A rule with at most two different answers per graph hits at most four.
theorem two_answers (a b t : List Bool) :
    ((t == a) || (t == b)).toNat ≤ (t == a).toNat + (t == b).toNat := by
  cases h : (t == a) <;> cases j : (t == b) <;> decide

def normalize (k : Bank) (w : List Bool) := [w[0]!, code k w[1]!, w[2]!]

theorem conserved (k : Bank) (v x b q : Bool) :
    normalize k (gold k v x b q) = gold .circuit v x b q := by
  cases k <;> cases v <;> cases x <;> cases b <;> cases q <;> decide

def solutions (k : Bank) (v : Bool) (a b : List Bool) :=
  grid.countP fun r =>
    let t := gold k v r.1 r.2.1 r.2.2
    t == a || t == b

def words3 := grid.map fun r => [r.1,r.2.1,r.2.2]
theorem shortcut : (banks.all fun k => bits.all fun v =>
    words3.all fun a => words3.all fun b => decide (solutions k v a b ≤ 4)) = true := by
  native_decide

-- Private rows hold three input bits and six answer triples in canonical order.
def answer (s : List Bool) (j : Nat) (v : Bool) :=
  (s.drop (3 + 6*j + 3*v.toNat)).take 3

def metrics (s : List Bool) (j : Nat) :=
  let k := banks[j]!
  let g := fun v => gold k v s[0]! s[1]! s[2]!
  let a := answer s j
  let hits := fun i => bits.countP fun v => (a v)[i]? == (g v)[i]?
  let right := fun v => a v == g v
  [hits 0, hits 1, hits 2, bits.countP right,
   bits.countP fun v => a v == g ((a v)[0]!),
   (bits.all right).toNat,
   (bits.all fun v => a v == g (!v)).toNat,
   ((a false)[0]! != (a true)[0]!).toNat]

def row (str : String) :=
  let s := str.toList.map (· == '1')
  let allSame := fun v => (List.range 3).all fun j =>
    normalize banks[j]! (answer s j v) == answer s 0 v
  let allRight := fun v => allSame v && answer s 0 v == gold .circuit v s[0]! s[1]! s[2]!
  let ok := bits.all allRight
  (List.range 3).flatMap (metrics s) ++
   [bits.countP allSame, bits.countP allRight, ok.toNat,
    (ok && s[0]! != s[1]!).toNat, (ok && s[0]! == s[1]!).toNat]

def audit (rows : String) :=
  (rows.splitOn " ").foldl (fun acc s => List.zipWith (· + ·) acc (row s)) (List.replicate 29 0)
end Transfer
