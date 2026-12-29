import Std

namespace Emergence

-- Deterministic overlap algebra after independence and unit variance.
def overlap (n l : Int) := max (n-l) 0
def step (n l : Int) := 2 * overlap n l
def pulse (n l : Int) := 2 * (2*overlap n l - 3*overlap n (2*l) + overlap n (4*l))

-- These are excess variances of the unscaled sum. Divide by n.
theorem before (n l : Int) (hl : 0 < l) (h : n ≤ l) :
    step n l = 0 ∧ pulse n l = 0 := by
  unfold step pulse overlap
  omega

theorem onset (l : Int) (hl : 0 < l) :
    step (2*l) l = 2*l ∧ pulse (2*l) l = 4*l := by
  unfold step pulse overlap
  omega

theorem after (n l : Int) (hl : 0 < l) (h : 4*l ≤ n) :
    pulse n l = 0 ∧ 2*n - step n l = 2*l := by
  unfold step pulse overlap
  omega

theorem shape (n l : Int) (hl : 0 < l) :
    (pulse n l > 0 ↔ l < n ∧ n < 4*l) ∧
    (step n l > 0 ↔ l < n) := by
  unfold step pulse overlap
  omega

-- On a finite horizon a larger lag remains completely hidden.
theorem no_horizon (h : Int) (hh : 0 < h) :
    (∀ n : Int, n ≤ h → step n h = 0) ∧ (∀ n : Int, 4*h ≤ n → step n h ≥ n) := by
  constructor
  · exact fun n hn => (before n h hh hn).1
  · intro n hn
    have ht := (after n h hh hn).2
    omega

-- The two innovation laws have fourth cumulants -2 and +1.
-- If m independent terms overlap, their weights are 0 or 2 instead of two 1s.
def fourth (n m : Int) (pos : Bool) := 2*n + (if pos then 14 else -2)*m
theorem fourth_bound (n m : Int) (h : 0 ≤ m) (u : m ≤ n) (p : Bool) :
    0 ≤ fourth n m p ∧ fourth n m p ≤ 16*n := by
  cases p <;> simp [fourth] <;> omega

theorem balanced_fourth (n l : Int) (h : 0 < l) (hn : 4*l ≤ n) (p : Bool) :
    2*fourth n (overlap n l) p + 3*fourth n (overlap n (2*l)) (!p) +
      fourth n (overlap n (4*l)) p = 48*n - 72*l := by
  cases p <;> simp [fourth,overlap] <;> omega

theorem iid_shape_gap (n : Int) : 12*n - (-2)*(12*n) = 36*n := by omega

-- Exact finite sensor grid. Each stored number is 128*(V-12).
structure World where
  j : Nat
  s : Int
  transient : Bool
  deriving DecidableEq, Repr
def base : World := ⟨0,0,false⟩
def menu : List Nat := [1,2,3,4,5,6,7,8]
def catalog : List World := base :: menu.flatMap fun j =>
  [⟨j,-1,false⟩, ⟨j,-1,true⟩, ⟨j,1,false⟩, ⟨j,1,true⟩]
def gap (w : World) (t : Nat) : Int :=
  let l : Int := 2^(w.j-1)
  let n : Int := 2^t
  let total := if w.transient then pulse n l else step n l
  (128*w.s*total)/n
def limitGap (w : World) : Int := if w.transient then 0 else 2*w.s

-- Check divisibility and matching fixtures directly from overlap counts.
def exactGrid (w : World) (t : Nat) : Bool :=
  let l : Int := 2^(w.j-1)
  let n : Int := 2^t
  let total := if w.transient then pulse n l else step n l
  gap w t * n == 128*w.s*total

set_option maxRecDepth 8192
set_option maxHeartbeats 2000000
theorem no_rounding : catalog.all (fun w => menu.all (exactGrid w)) = true := by decide

-- A balanced rival can differ on any one index and nowhere else.
theorem missed_scale : menu.all (fun j =>
    menu.all (fun t => gap ⟨j,1,true⟩ t == if j == t then 256 else 0)) = true := by decide

-- Tabulate responses first so pairwise comparisons do not expand powers repeatedly.
structure Row where
  lab : Int
  last : Int
  penult : Int
  values : List Int

def table : List Row := catalog.map fun w =>
  ⟨limitGap w, gap w 8, gap w 7, menu.map (gap w)⟩

abbrev apart (a b : Int) (k : Nat) := (a-b).natAbs ≥ k
def limitTest (r t : Row) : Bool :=
  (r.lab == t.lab) ||
    (decide (apart r.last t.last 1) &&
      (decide (apart r.last t.last 128) || decide (apart r.penult t.penult 128)))

theorem last_and_pair : table.all (fun r => table.all (limitTest r)) = true := by decide

def separated (r t : Row) : Bool :=
  (r.values.zip t.values).any (fun z => decide (apart z.1 z.2 128))
def allDifferent : List Row → Bool
  | [] => true
  | r :: rs => rs.all (separated r) && allDifferent rs

theorem all_scales : allDifferent table = true := by decide

-- Any scale below 8 misses the last single echo. Last alone has gap only 1/128.
theorem sharp :
    (menu.take 7).all (fun t => gap ⟨8,1,false⟩ t == gap base t) = true ∧
    gap base 8 = 0 ∧ gap ⟨8,1,false⟩ 8 = 128 ∧
    gap ⟨8,1,true⟩ 8 = 256 ∧ gap ⟨1,1,false⟩ 8 = 255 := by decide

-- Exploratory meter at n=256. M is the sum of fourth powers of source
-- coefficients. For the two innovation laws 65536*K is M or -2M.
-- The early balanced tag intentionally forgets the echo sign.
inductive Tag where
  | white | up | down | early | lastUp | lastDown
  deriving DecidableEq
open Tag

def valid (a : Tag) (l : Int) : Prop :=
  match a with
  | white => l = 0
  | up | down => 1 ≤ l ∧ l ≤ 128
  | early => 1 ≤ l ∧ l ≤ 64
  | lastUp | lastDown => l = 128

def code (a : Tag) (l : Int) : Int :=
  match a with
  | white => 3072
  | up => 6656 - 14*l
  | down => 2560 + 2*l
  | early => 12288 - 72*l
  | lastUp => 6656
  | lastDown => 2560

theorem single_code (l : Int) (hl : 1 ≤ l) (hu : l ≤ 128) :
    2560 + fourth 256 (overlap 256 l) true = code up l ∧
    2560 + fourth 256 (overlap 256 l) false = code down l := by
  simp [fourth,overlap,code]
  omega

theorem last_codes (p : Bool) :
    2*fourth 256 128 p + 3*fourth 256 0 (!p) + fourth 256 0 p =
    code (if p then lastUp else lastDown) 128 := by cases p <;> decide

theorem code_positive (a : Tag) (l : Int) (h : valid a l) :
    2560 ≤ code a l := by cases a <;> simp [valid,code] at * <;> omega

theorem meter_separation (a b : Tag) (l m : Int) (ha : valid a l) (hb : valid b m)
    (lo : code a l - code b m < 2) (hi : code b m - code a l < 2) :
    a = b ∧ l = m := by
  cases a <;> cases b <;> simp [valid,code] at * <;> omega

theorem sharp_fourth : code down 2 - code down 1 = 2 := by decide

#print axioms single_code
#print axioms last_codes
#print axioms code_positive
#print axioms meter_separation
#print axioms sharp_fourth

#print axioms before
#print axioms onset
#print axioms after
#print axioms shape
#print axioms no_horizon
#print axioms fourth_bound
#print axioms balanced_fourth
#print axioms iid_shape_gap
#print axioms no_rounding
#print axioms missed_scale
#print axioms last_and_pair
#print axioms all_scales
#print axioms sharp
end Emergence
