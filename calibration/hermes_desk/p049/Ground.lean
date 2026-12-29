import Std
namespace Ground

-- Direct and mediated circuits coincide under ordinary operation.
def source (x relay via : Bool) := if via then relay else x

inductive Domain where | native | water | archive
  deriving DecidableEq, Inhabited

def encode (d : Domain) (y : Bool) := if d == .archive then !y else y

def effective : Domain → Bool → Bool → Bool
  | .native, a, _ => a
  | .water, a, b => a || b
  | .archive, a, b => a && b

def out : Domain → Bool → Bool → Bool → Bool → Bool
  | .native, x, a, _, v => if v then a else x
  | .water, x, a, b, v => if v then a || b else x
  | .archive, x, a, b, v => if v then !a || !b else !x

theorem transport (d : Domain) (x a b v : Bool) :
    out d x a b v = encode d (source x (effective d a b) v) := by
  cases d <;> cases x <;> cases a <;> cases b <;> cases v <;> rfl

theorem distinguish (d : Domain) (x a b : Bool) :
    out d x a b false ≠ out d x a b true ↔ effective d a b ≠ x := by
  cases d <;> cases x <;> cases a <;> cases b <;> decide

def pins : Domain → Bool → Bool → Bool × Bool
  | .native, m, _ => (m,m)
  | .water, m, rev => if rev then (m,false) else (false,m)
  | .archive, m, rev => if rev then (m,true) else (true,m)

def trial (d : Domain) (x m v rev : Bool) :=
  out d x (pins d m rev).1 (pins d m rev).2 v

theorem realizes (d : Domain) (x m v rev : Bool) :
    trial d x m v rev = encode d (source x m v) := by
  cases d <;> cases x <;> cases m <;> cases v <;> cases rev <;> decide

theorem sham (d : Domain) (x r : Bool) :
    trial d x x true r = trial d x x false r := by
  cases d <;> cases x <;> cases r <;> decide

def inferParent (d : Domain) (x obs : Bool) := obs != encode d x

theorem identifies (d : Domain) (x v rev : Bool) :
    inferParent d x (trial d x (!x) v rev) = v := by
  cases d <;> cases x <;> cases v <;> cases rev <;> decide

theorem falsification (d : Domain) (x m v q rev : Bool) :
    trial d x m v rev ≠ encode d q ↔ source x m v ≠ q := by
  rw [realizes]
  cases d <;> cases q <;> cases h : source x m v <;> decide

-- A native success must precede any credited transfer.
def stable (native repeatHit : Bool) := native && repeatHit
def retained (n r w a : Bool) := stable n r && w && a

theorem no_rescue (n r w a : Bool) (h : retained n r w a = true) :
    n = true ∧ r = true := by
  simp [retained, stable] at h
  exact h.1.1

theorem monotone (n r w a : Bool) :
    (retained n r w a).toNat ≤ (stable n r).toNat := by
  cases n <;> cases r <;> cases w <;> cases a <;> decide

def ds := [Domain.native, Domain.native, Domain.water, Domain.archive]
def answer (d : Domain) (x v test q control rev : Bool) :=
  let y := trial d x (if control then x else !x) v rev
  if test then y != encode d q else if q then y else inferParent d x y

theorem opposing (d : Domain) (x test q rev : Bool) :
    answer d x false test q false rev ≠ answer d x true test q false rev := by
  cases d <;> cases x <;> cases test <;> cases q <;> cases rev <;> decide

-- Private blocks are ordered by seat, input, then task, four per direction.
abbrev Bits := List Bool
def parse (s : String) := s.toList.map (· == '1')
def hits (s : Bits) (rev : Bool) (i : Nat) (control v : Bool) :=
  let gold := answer ds[i]! s[0]! v s[1]! s[2]! control rev
  s[3 + 4*i + 2*control.toNat + v.toNat]! == gold

def pair (s : Bits) (rev control : Bool) (i : Nat) :=
  hits s rev i control false && hits s rev i control true

def code (s : Bits) (rev : Bool) :=
  (List.range 4).foldl (fun k i => 2*k + (pair s rev false i).toNat) 0

def row (s earlier : Bits) (rev second : Bool) :=
  let h := fun i v => hits s rev i false v
  let ok := fun (z : Bits) (n : Nat) => (List.range n).all (pair z rev false)
  let control := fun i => (s[1]! || s[2]!) && pair s rev true i
  let extra := fun n => ok s n && (List.range n).all control
  let repeatOK := fun n => second && ok s n && ok earlier n
  let idx := code s rev
  ((List.range 16).map fun k => (idx == k).toNat) ++
  ((List.range 4).map fun i => (h i false).toNat + (h i true).toNat) ++
  ((List.range 4).map fun i => (control i).toNat) ++
  ([1,2,3].map fun i => [false,true].countP fun v => h 0 v && h i v) ++
  [(extra 2).toNat,(extra 4).toNat,(repeatOK 2).toNat,(repeatOK 4).toNat]

def audit (data : String) :=
  let rows := (data.splitOn " ").map parse
  (List.range 3).map fun t =>
    (List.range 48).foldl (fun acc i =>
      if min 2 (i % 4) == t then
        let metrics := row rows[i]! rows[i-4]! (i / 8 % 2 == 1) (i % 8 >= 4)
        List.zipWith (· + ·) acc metrics
      else acc) (List.replicate 31 0)
end Ground
