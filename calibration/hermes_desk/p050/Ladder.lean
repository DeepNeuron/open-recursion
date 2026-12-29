import Std
namespace Ladder

-- A lamp reads the switch directly or the intervened relay.
def lamp (x m via : Bool) := if via then m else x
def water (x a b via : Bool) := if via then a || b else x
def blocked (x a b via : Bool) := if via then !a || !b else !x

theorem identify (x via : Bool) : (lamp x (!x) via != x) = via := by
  cases x <;> cases via <;> decide

theorem control (x : Bool) : lamp x x true = lamp x x false := rfl

theorem waterRule (x a b v : Bool) : water x a b v = lamp x (a || b) v := rfl

theorem archiveRule (x a b v : Bool) : blocked x a b v = !lamp x (a && b) v := by
  cases x <;> cases a <;> cases b <;> cases v <;> decide

theorem mappings (x m v rev : Bool) :
    water x (rev && m) (!rev && m) v = lamp x m v ∧
    blocked x (rev || m) (!rev || m) v = !lamp x m v := by
  cases x <;> cases m <;> cases v <;> cases rev <;> decide

-- A wrong mechanism can agree on the sham, never throughout the domain.
theorem separate (x : Bool) :
    water x false (!x) true ≠ water x false (!x) false ∧
    blocked x true (!x) true ≠ blocked x true (!x) false := by
  cases x <;> decide

theorem sameAnswer (a b : Bool) :
    (a == b).toNat + (a == !b).toNat = 1 := by
  cases a <;> cases b <;> decide

-- Each list is in (context, varying bit) order. Use the truth tables,
-- independently of the Python prompt generator and its answer function.
abbrev Bits := List Bool
def readBits (s : String) := s.toList.map (· == '1')
def keys : List Bits := ["01", "0110", "0110", "0110", "0011",
  "0110", "0110", "0110", "0011", "1001", "1100"].map readBits
def starts := [0,2,6,10,14,18,22,26,30,34,38]
def segment (s : Bits) (i : Nat) := (s.drop starts[i]!).take keys[i]!.length
def matchesAt (s : Bits) (i : Nat) := segment s i == keys[i]!

def stats (s : Bits) (i : Nat) : List Nat :=
  let a := segment s i
  let h := List.zipWith (· == ·) a keys[i]!
  let js := List.range (a.length / 2)
  [h.count true, js.countP (fun j => a[2*j]! != a[2*j+1]!),
   js.countP (fun j => h[2*j]! && h[2*j+1]!)]

def stages (s : Bits) : Bits :=
  [matchesAt s 0, matchesAt s 1, matchesAt s 2, matchesAt s 3 && matchesAt s 4,
   [5,6,7,8,9,10].all (matchesAt s)]

def code (b : Bits) := b.foldl (fun k v => 2*k + v.toNat) 0
def one (s t : Bits) :=
  let stable := fun i => matchesAt s i && matchesAt t i
  let k := code (List.zipWith (· && ·) (stages s) (stages t))
  ((List.range 11).flatMap (fun i => stats s i ++ stats t i)) ++
  (stages s ++ stages t ++ [[5,6].all stable, [7,8,9,10].all stable]).map Bool.toNat ++
  (List.range 32).map (fun i => (i == k).toNat)

def audit (raw : String) :=
  let rows := (raw.splitOn " ").map readBits
  (List.range 6).foldl (fun acc i =>
    List.zipWith (· + ·) acc (one rows[2*i]! rows[2*i+1]!)) (List.replicate 110 0)

-- A failure cannot be silently erased by the next success.
def contiguous : Bits → Bool
  | [] => true
  | b :: bs => if b then contiguous bs else bs.all (!·)

theorem noLatePass (front tail : Bits) (h : contiguous (front ++ [false] ++ tail) = true) :
    true ∉ tail := by
  induction front with
  | nil => simpa [contiguous] using h
  | cons a as ih =>
    cases a
    · simp [contiguous] at h
      exact h.2
    · exact ih (by simpa [contiguous] using h)

inductive Result where | supports | refutes | inconclusive deriving DecidableEq

def outcome (violations coverage : Nat) : Result :=
  if violations > 0 then .refutes else if coverage < 2 then .inconclusive else .supports

theorem noVacuousSupport (c : Nat) (h : c < 2) : outcome 0 c = .inconclusive := by
  simp [outcome, h]

theorem witness (v c : Nat) (h : 0 < v) : outcome v c = .refutes := by
  simp [outcome, h]

end Ladder
