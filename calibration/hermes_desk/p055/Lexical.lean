import Std
namespace Lexical

-- The order of the two definitions is irrelevant to denotation.
def truth (state term swap neg : Bool) := ((state == (term != swap)) != neg)

theorem reverseDictionary (s t m n : Bool) :
    truth s t (!m) n = !truth s t m n := by cases s <;> cases t <;> cases m <;> cases n <;> rfl

theorem antonym (s t m n : Bool) :
    truth s (!t) m n = truth s t m (!n) := by cases s <;> cases t <;> cases m <;> cases n <;> rfl

theorem doubleNegation (s t m n : Bool) :
    truth s t m (!(!n)) = truth s t m n := by simp

-- Unchanged endpoint answers alone carry no information about inversion.
theorem constantShortcut (x : Bool) :
    (x == x && x == !x && x == x) = false := by cases x <;> rfl

def pattern (x y z w : Nat) := x == z && y == w && x+y == 1

theorem dictionaryBlind (x z : Nat) : pattern x x z z = false := by
  simp [pattern]
  omega

-- An inverted reader has perfect change behavior while getting every label wrong.
example : pattern 0 1 0 1 = true ∧ truth false false false false = true := by decide

abbrev Row := Array Nat
def raw (r : Row) (o a d i : Nat) := r[84*o+12*a+4*d+i]!
def hit (r : Row) (o a d i : Nat) :=
  let state := decide (2 ≤ i)
  let term := i%2 == 1
  let swap := a == 4 || a == 6
  raw r o a d i == (truth state term swap (d == 1)).toNat

def four := [0,1,2,3]
def depths := [0,1,2]
def pass (r : Row) (o a d : Nat) := four.all (hit r o a d)

def cell (r : Row) (o a d : Nat) :=
  let xs := four.map (raw r o a d)
  let ok := hit r o a d
  [xs.countP (· < 2), xs.count 1, four.countP ok,
   [0,2].countP (fun i => ok i && ok (i+1)),
   [0,1].countP (fun i => ok i && ok (i+2)), (pass r o a d).toNat]

def arm (r : Row) (o a : Nat) :=
  let ok := hit r o a
  let x := raw r o a
  depths.flatMap (cell r o a) ++
    [four.countP (fun i => ok 0 i && ok 2 i),
     four.countP (fun i => x 0 i < 2 && x 0 i == x 1 i && x 1 i == x 2 i),
     four.countP (fun i => depths.all (fun d => ok d i)),
     (depths.all (pass r o a)).toNat]

def joint (r : Row) (o d : Nat) :=
  let ok := fun a => pass r o a d
  let x := fun a => raw r o a d
  let same := fun a b => four.countP (fun i => x a i < 2 && x a i == x b i)
  let allMaps := [3,4,5,6].all ok
  [(ok 0 && ok 1).toNat, (ok 1 && ok 2).toNat, (ok 3 && ok 4).toNat,
   (ok 5 && ok 6).toNat, allMaps.toNat, (ok 0 && allMaps).toNat,
   same 3 4 + same 5 6, same 3 5 + same 4 6,
   four.countP (fun i => pattern (x 3 i) (x 4 i) (x 5 i) (x 6 i))]

def one (r : Row) :=
  let part := fun o => (List.range 7).flatMap (arm r o) ++ depths.flatMap (joint r o)
  let sums := four.foldl (fun acc o => List.zipWith (· + ·) acc (part o)) (List.replicate 181 0)
  let x := r[336]!
  let y := r[337]!
  sums ++ [[x,y].countP (· < 2),(x == 1).toNat + (y == 0).toNat,(x == 1 && y == 0).toNat]

def audit (s : String) :=
  (s.splitOn " ").foldl (fun acc row =>
    let r := row.toList.map (fun c => c.toNat - '0'.toNat)
    List.zipWith (· + ·) acc (one r.toArray)) (List.replicate 184 0)
end Lexical
