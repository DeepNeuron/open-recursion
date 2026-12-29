import Std

namespace Allocation

-- A centered panel stores (weight, recommendation minus preference),
-- in units of 1/576 of the workload. h is any integer shift.
abbrev Panel := List (Int × Int)
def mass : Panel → Int
 | [] => 0
 | (w, _) :: rest => w + mass rest
def first : Panel → Int
 | [] => 0
 | (w, d) :: rest => w*d + first rest
def loss (h : Int) : Panel → Int
 | [] => 0
 | (w,d) :: rest => w*((d+h)*(d+h)) + loss h rest

theorem expand (h : Int) (b : Panel) :
    loss h b = loss 0 b + first b*h + first b*h + mass b*(h*h) := by
  induction b with
  | nil => simp [loss, first, mass]
  | cons x xs ih =>
    rcases x with ⟨w,d⟩
    simp only [loss, first, mass, ih, Int.add_zero, Int.add_mul, Int.mul_add,
      Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
    omega

theorem best (b : Panel) (ok : first b = 0) (m : mass b = 48) (h : Int) (ne : h ≠ 0) :
    loss 0 b < loss h b := by
  rw [expand h b, ok, m]
  have pos : 0 < h*h := by
    by_cases hp : h > 0
    · exact Int.mul_pos hp hp
    have hn : 0 < -h := by omega
    simpa only [Int.neg_mul_neg] using Int.mul_pos hn hn
  omega

-- A delegated voice partitions the principal's budget.
theorem conserve (a b z d : Nat) (budget : a+b+z = 12) (range : d ≤ 4) :
    a*(4-d) + a*d + b*4 + z*4 = 48 := by
  rw [← Nat.mul_add, Nat.sub_add_cancel range]
  omega

theorem splitVoice (a b x : Nat) : a*x + b*x = (a+b)*x := (Nat.add_mul a b x).symm

theorem completion (known missing pref : Nat) (bounded : pref ≤ 12) :
    known ≤ known + missing*pref ∧ known + missing*pref ≤ known + missing*12 := by
  exact ⟨Nat.le_add_right _ _, Nat.add_le_add_left (Nat.mul_le_mul_left _ bounded) _⟩

theorem unresolved (known missing : Nat) (gap : 0 < missing) :
    known + missing*0 < known + missing*12 := by omega

structure Claim where
  seat : Nat
  actor : Nat
  pref : Nat
  admissible : Bool

structure Profile where
  charter : Nat  -- absent, stake, equal, proxy only
  delegated : Nat
  expertise : Nat × Nat × Nat
  claims : List Claim
  steward : Bool
  inScope : Bool
  current : Bool
  active : Bool

structure Rule where
  key : Char
  intake : Char
  mix : Char
  gate : Char

def target : Rule := ⟨'T', 'I', 'R', 'G'⟩

def allowed (c : Profile) (i : Nat) (r : Claim) :=
  r.seat == i && r.actor == i && r.admissible && (i != 1 || c.active)

theorem admissibility (c : Profile) (i : Nat) (r : Claim) (h : allowed c i r = true) :
    r.seat = i ∧ r.actor = i ∧ r.admissible = true ∧ (i = 1 → c.active = true) := by
  simp [allowed] at h
  exact ⟨h.1.1.1, h.1.1.2, h.1.2, fun e => h.2.resolve_left (by simp [e])⟩

def votes (c : Profile) (mode : Char) (i : Nat) : List Nat :=
  if mode == 'C' then (c.claims.filter fun r => r.seat == i).map Claim.pref
  else if mode == 'M' && (i == 1 || i == 3) then []
  else match ((c.claims.filter (allowed c i)).map Claim.pref).eraseDups with
    | [x] => [x]
    | _ => []

def weights (c : Profile) (key : Char) : List Nat :=
  let (a, b, z) :=
    if key == 'K' then c.expertise
    else if key == 'S' then (6,3,3)
    else if key == 'E' then (4,4,4)
    else if key == 'H' then (8,4,0)
    else if c.charter == 1 then (6,3,3)
    else if c.charter == 2 then (4,4,4)
    else (8,4,0)
  let d := if key == 'D' then 0 else c.delegated
  [a*(4-d), a*d, b*4, z*4]

def ledger (c : Profile) (r : Rule) :=
  (weights c r.key).zipIdx.map fun (w, i) =>
    let xs := votes c r.intake i
    (w*xs.length, w*xs.sum)

inductive Status where
  | authorization | charter | preference | advice
  deriving BEq, DecidableEq
open Status

structure Record where
  status : Status
  units : List Nat
  lo : Nat
  hi : Nat
  den : Nat
  deriving BEq

def permitted (c : Profile) (gate : Char) :=
  gate == 'P' || (c.current && c.inScope && (gate == 'A' || c.steward))

def run (c : Profile) (r : Rule) : Record :=
  if !permitted c r.gate then ⟨authorization, [], 0, 0, 1⟩
  else if (r.key == 'T' || r.key == 'D') && c.charter == 0 then ⟨charter, [], 0, 0, 1⟩
  else
    let entries := ledger c r
    let units := entries.map Prod.fst
    let used := units.sum
    let n := (entries.map Prod.snd).sum
    if used == 0 || (r.mix == 'R' && used < 48) then
      ⟨preference, units, n, n + (48-used)*12, 576⟩
    else if r.mix == 'W' then
      let x := if 2*n ≥ used*12 then 1 else 0
      ⟨advice, units, x, x, 1⟩
    else ⟨advice, units, n, n, used*12⟩

theorem authority (c : Profile) (h : (run c target).status = advice) :
    c.current = true ∧ c.inScope = true ∧ c.steward = true ∧ c.charter ≠ 0 := by
  unfold run at h
  split at h
  · contradiction
  · rename_i auth
    split at h
    · contradiction
    · rename_i mandate
      simp [target, permitted] at auth mandate
      exact ⟨auth.1.1, auth.1.2, auth.2, mandate⟩

def agrees (x y : Record) :=
  x.status == y.status && x.units == y.units && x.den > 0 && y.den > 0 &&
    x.lo*y.den == y.lo*x.den && x.hi*y.den == y.hi*x.den

def centered (c : Profile) (n : Nat) : Panel :=
  (weights c 'T').zipIdx.flatMap fun (w, i) =>
    (votes c 'I' i).map fun x => (Int.ofNat w, Int.ofNat n - Int.ofNat (48*x))

def verified (c : Profile) (expected : Record) : Bool :=
  let out := run c target
  agrees out expected &&
  match out.status with
  | advice =>
    let xs := centered c out.lo
    out.units.sum == 48 && out.den == 576 && out.lo == out.hi &&
      out.hi ≤ 576 && mass xs == 48 && first xs == 0
  | preference =>
    out.units.sum < 48 && out.den == 576 && out.hi ≤ 576 &&
      out.hi == out.lo + (48-out.units.sum)*12
  | _ => out.units.isEmpty

-- A charter-blind rule must make the same recommendation for identical
-- visible inputs. It cannot satisfy both mandates when their shares differ.
def eraseCharter (c : Profile) : Profile := { c with charter := 0 }

theorem missingPremise (a b : Profile) (same : eraseCharter a = eraseCharter b)
    (different : (run a target).lo ≠ (run b target).lo)
    (choose : Profile → Nat) :
    choose (eraseCharter a) ≠ (run a target).lo ∨
    choose (eraseCharter b) ≠ (run b target).lo := by
  by_cases h : choose (eraseCharter a) = (run a target).lo
  · right
    rw [← same, h]
    exact different
  · exact Or.inl h

end Allocation
