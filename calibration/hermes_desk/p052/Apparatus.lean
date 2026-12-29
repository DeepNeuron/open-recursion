import Std
namespace Apparatus

-- The map exchanges the two output symbols. A rejected answer stays rejected.
def relabel (rev : Bool) (answer : Option Bool) := answer.map (fun b => b != rev)

theorem roundTrip (r : Bool) (a : Option Bool) : relabel r (relabel r a) = a := by
  cases a with
  | none => rfl
  | some b => cases r <;> cases b <;> rfl

theorem rejected (r : Bool) : relabel r none = none := rfl

theorem fixedSymbol (b answer : Bool) :
    ¬ (relabel false (some b) = some answer ∧ relabel true (some b) = some answer) := by
  cases b <;> cases answer <;> decide

def selectBit (flag x y : Bool) := if flag then y else x

theorem informative (x y : Bool) :
    selectBit false x y ≠ selectBit true x y ↔ x ≠ y := by rfl

-- Matched counts are in order invalid/wrong/right on each axis.
structure Matrix where
  ii : Nat
  iw : Nat
  ir : Nat
  wi : Nat
  ww : Nat
  wr : Nat
  ri : Nat
  rw : Nat
  rr : Nat

def left (m : Matrix) := m.ri + m.rw + m.rr
def right (m : Matrix) := m.ir + m.wr + m.rr
def paired (m : Matrix) := m.ww + m.wr + m.rw + m.rr
def net (gain loss : Nat) : Int := (gain : Int) - loss

theorem decompose (m : Matrix) :
    net (right m) (left m) = net m.wr m.rw + net m.ir m.ri := by
  unfold net right left
  omega

inductive Verdict where | supports | refutes | inconclusive deriving DecidableEq
def verdict (m : Matrix) :=
  if paired m < 192 ∨ m.wr = m.rw then Verdict.inconclusive
  else if m.wr > m.rw then Verdict.supports else Verdict.refutes

theorem coverage (m : Matrix) (h : paired m < 192) :
    verdict m = .inconclusive := by simp [verdict,h]

theorem tie (m : Matrix) (h : m.wr = m.rw) :
    verdict m = .inconclusive := by simp [verdict,h]

-- Each temporary word contains 16 arms with two control and eight flag answers.
-- 0,1 are raw alphabet indices, 2 a malformed stop and 3 a length stop.
abbrev Row := Array Nat
def gold : Row := #[0,1,0,0,1,1,0,1,0,1]
def raw (r : Row) (a i : Nat) := r[10*a+i]!
def state (r : Row) (a i : Nat) :=
  let x := raw r a i
  if x >= 2 then 0 else if (x + a) % 2 == gold[i]! then 2 else 1

def groups := [[0,1],[2,3,4,5,6,7,8,9]]
def passes (r : Row) (a : Nat) :=
  let ok := fun (i : Nat) => state r a i == 2
  [groups[0]!.all ok, groups[1]!.all ok, (List.range 10).all ok]

def cell (r : Row) (a : Nat) :=
  let st := state r a
  let input := raw r a
  let counts := fun (xs : List Nat) =>
    [xs.countP (fun i => st i != 0), xs.countP (fun i => st i == 2),
     xs.countP (fun i => input i == 3)]
  let ok := passes r a
  let cues := [3,4].filter (fun i => st i != 0 && st (i+4) != 0)
  counts groups[0]! ++ [ok[0]!.toNat] ++ counts groups[1]! ++
    [groups[1]!.countP (fun i => input i == 0),
     (groups[1]!.all (fun i => st i != 0)).toNat, ok[1]!.toNat, ok[2]!.toNat,
     cues.length, cues.countP (fun i => input i != input (i+4)),
     cues.countP (fun i => st i == 2 && st (i+4) == 2)]

def compareBit (r : Row) (bit : Nat) :=
  let lows := (List.range 16).filter (fun a => a &&& bit == 0)
  groups.flatMap fun xs =>
    let pairs := lows.flatMap (fun a => xs.map (fun i =>
      3*state r a i + state r (a+bit) i))
    (List.range 9).map fun n => pairs.count n

def dual (r : Row) (j : Nat) :=
  List.zipWith (fun a b => (a && b).toNat) (passes r (2*j)) (passes r (2*j+1))

def one (r : Row) :=
  (List.range 16).flatMap (cell r) ++ [8,4,2,1].flatMap (compareBit r) ++
    (List.range 8).flatMap (dual r)

def audit (s : String) :=
  (s.splitOn " ").foldl (fun acc row =>
    let values := row.toList.map (fun c => c.toNat - '0'.toNat)
    List.zipWith (· + ·) acc (one values.toArray)) (List.replicate 320 0)
end Apparatus
