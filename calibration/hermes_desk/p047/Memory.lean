import Std
namespace Memory

def direction (x y : Nat) : Char :=
  if y > x then 'E' else if y < x then 'D' else 'S'

def key (b i l : Nat) (_joint : Nat) : List Char :=
  [direction b l, direction i l]

theorem artifact_irrelevant (b i l x y : Nat) : key b i l x = key b i l y := rfl

theorem gain_with_decay (b i l j : Nat) (h : b < l) (k : l < i) :
    key b i l j = ['E', 'D'] := by
  simp [key, direction, h, k, Nat.not_lt_of_ge (Nat.le_of_lt k)]

theorem wrong_order (b i l j : Nat) (h : direction b l ≠ direction i l) :
    key b i l j ≠ key i b l j := by simp [key, h]

-- Dependence on a note is compatible with no change to the model.
-- Reset equality requires a deterministic response function on identical inputs.
theorem reset {X N Y : Type} (f : X → Option N → Y) (x : X)
    (a b : Option N) (ha : a = none) (hb : b = none) : f x a = f x b := by
  rw [ha, hb]

theorem paired_balance (a b : Bool) :
    a.toNat + (b && !a).toNat = b.toNat + (a && !b).toNat := by
  cases a <;> cases b <;> decide

def bit (s : List Char) (i : Nat) := (s[i]?.getD '0').toNat - '0'.toNat
def target (s : List Char) := key (bit s 1) (bit s 2) (bit s 3) 0
def response (s : List Char) (a j : Nat) := (s.drop (4 + 4*a + 2*j)).take 2
def solved (s : List Char) (a : Nat) :=
  response s a 0 == target s && response s a 1 == target s

def counts (s : List Char) (a : Nat) : List Nat :=
  let x := response s a 0
  let y := response s a 1
  let g := target s
  let good := solved s a
  let resetOK := solved s 1
  let hits := fun i => (x[i]? == g[i]?).toNat + (y[i]? == g[i]?).toNat
  [hits 0, hits 1, (x == g).toNat + (y == g).toNat, good.toNat, (x != y).toNat,
   (good && !resetOK).toNat, (resetOK && !good).toNat]

def pair (word : String) : List Nat :=
  let s := word.toList
  let drift := fun j => (response s 0 j != response s 1 j).toNat
  let delta := fun a =>
    [(solved s 4 && !solved s a).toNat, (solved s a && !solved s 4).toNat,
     (response s 4 0 != response s a 0 || response s 4 1 != response s a 1).toNat]
  let bank := fun a => (List.range 2).flatMap fun k =>
    if bit s 0 == k then counts s a else List.replicate 7 0
  [drift 0 + drift 1] ++ (List.range 7).flatMap bank ++ [3,2,0,5,6].flatMap delta

def card (s : String) : List Nat :=
  let x := s.take 2 == "BI"
  let y := s.drop 2 == "BI"
  [x.toNat, y.toNat, (y && !x).toNat, (x && !y).toNat]

def totals (xs : String) (f : String → List Nat) (n : Nat) :=
  (xs.splitOn " ").foldl (fun acc x => List.zipWith (· + ·) acc (f x)) (List.replicate n 0)

def audit (data cards : String) :=
  let r := totals data pair (1 + 7*2*7 + 5*3)
  r.take 1 ++ totals cards card 4 ++ r.drop 1
end Memory
