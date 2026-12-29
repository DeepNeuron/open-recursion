import Std
namespace Conditional

def pick (right x y : Bool) := if right then y else x
def named (rev query x y : Bool) := if query == rev then x else y
def invert (x : Bool) := if x then false else true
def compose (r x y : Bool) := invert (pick r x y)

theorem binding (rev r x y : Bool) : named rev (rev != r) x y = pick r x y := by
  cases rev <;> cases r <;> rfl

theorem composition (r x y : Bool) : compose r x y = !pick r x y := by
  cases r <;> cases x <;> cases y <;> rfl

theorem cueFlip (x y : Bool) : pick false x y ≠ pick true x y ↔ x ≠ y := by rfl

def normalize (flip output : Bool) := if flip then !output else output

theorem canonical (side flip target other : Bool) :
    let x := if side then other else target
    let y := if side then target else other
    normalize flip (if flip then compose side x y else pick side x y) = target := by
  cases side <;> cases flip <;> cases target <;> rfl

-- Sensitivity to the target and invariance to the distractor leave
-- two possible functions. Getting the orientation right selects one.
def selective (a b c d : Bool) := a ≠ c ∧ b ≠ d ∧ a = b ∧ c = d

theorem polarity (a b c d : Bool) : selective a b c d ↔
    (a = false ∧ b = false ∧ c = true ∧ d = true) ∨
    (a = true ∧ b = true ∧ c = false ∧ d = false) := by
  unfold selective
  cases a <;> cases b <;> cases c <;> cases d <;> decide

theorem oriented (a b c d : Bool) : (selective a b c d ∧ a = false) ↔
    [a,b,c,d] = [false,false,true,true] := by
  unfold selective
  cases a <;> cases b <;> cases c <;> cases d <;> decide

abbrev Bits := List Bool
def code (s : Bits) : Nat := s.foldl (fun n b => 2*n + b.toNat) 0
def plus (a b : List Nat) := List.zipWith (· + ·) a b
def hist (n : Nat) (xs : List Nat) := (List.range n).map (fun i => xs.count i)

-- Raw order per role is form, skill, side, left, right, then eight copies.
-- Permute the middle rows when the right slot is the target.
def table (s : Bits) (i j : Nat) :=
  let start := 40*(j/2) + 8*i + 4*(j%2)
  let order := if j%2 == 1 then [0,2,1,3] else [0,1,2,3]
  order.map fun k => normalize (decide (i ≥ 3)) s[start+k]!

def success (s : Bits) (i j : Nat) := code (table s i j) == 3

def stats (s : Bits) (i : Nat) :=
  let js := List.range 4
  let ok := success s i
  let mark := fun a b => (ok a).toNat + (ok b).toNat
  let switches := js.countP fun j =>
    let k := 40*(j/2) + 8*i + 1 + j%2
    s[k]! != s[k+4]!
  let solved := js.countP fun j =>
    let k := 40*(j/2) + 8*i + 1 + j%2
    let first := normalize (decide (i ≥ 3)) s[k]!
    let second := normalize (decide (i ≥ 3)) s[k+4]!
    first == (j%2 == 1) && second == !first
  hist 16 (js.map fun j => code (table s i j)) ++
    [mark 0 1, mark 2 3, mark 0 2, mark 1 3, (js.all ok).toNat, switches, solved]

def copies (s : Bits) :=
  let hits := fun (k : Nat) => (!s[80+2*k]!).toNat + s[81+2*k]!.toNat
  let ok := fun k => hits k == 2
  let joint := fun k => code [ok k,ok (k+1)]
  hist 4 [joint 0, joint 2] ++ [hits 0 + hits 2, hits 1 + hits 3,
    (ok 0 && ok 2).toNat, (ok 1 && ok 3).toNat]

def one (s : Bits) :=
  let tasks := List.range 5
  let profiles := (List.range 4).map fun j => code (tasks.map fun i => success s i j)
  tasks.flatMap (stats s) ++ hist 32 profiles ++ copies s

def audit (raw : String) :=
  (raw.splitOn " ").foldl (fun a w =>
    plus a (one (w.toList.map (· == '1')))) (List.replicate 155 0)

inductive Verdict where | supports | refutes | inconclusive deriving DecidableEq
def result (wins losses : Nat) : Verdict :=
  if wins > losses then .supports else if losses > wins then .refutes else .inconclusive

theorem matched (wins losses shared : Nat) :
    result (wins + shared) (losses + shared) = result wins losses := by
  simp [result, gt_iff_lt]

theorem tied (n : Nat) : result n n = .inconclusive := by simp [result]
end Conditional
