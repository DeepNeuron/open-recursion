import Init

namespace Repair

-- One possible ledger for each provisional choice. P is the recovered
-- previous value. It agrees with the alternative on the whole ledger.
structure Row where
  x : Bool
  y : Bool
  past : Bool
  deriving Inhabited

def readRule (k : Nat) (r : Row) : Bool :=
  if k == 0 then r.x else if k == 1 then r.y else r.past

def oldRow (old t : Bool) : Row := ⟨t,!t,if old then t else !t⟩

def archive (old t s : Bool) : List Row :=
  [oldRow old t, oldRow old (!t), ⟨s,s,s⟩]

def fresh (s : Bool) : List Row := [⟨!s,!s,false⟩,⟨!s,!s,true⟩]

theorem indistinguishable (old t s : Bool) :
    (archive old t s).map (readRule (!old).toNat) =
    (archive old t s).map (readRule 2) := by
  cases old <;> cases t <;> cases s <;> decide

-- Both corrections flip exactly the two disputed records and preserve
-- the anchor. They differ on exactly one novel input.
theorem changeTargets (old t s : Bool) :
    (archive old t s).map (readRule 2) =
    [!(readRule old.toNat (oldRow old t)), !(readRule old.toNat (oldRow old (!t))),s] ∧
    (fresh s).map (readRule (!old).toNat) = [!s,!s] ∧
    (fresh s).map (readRule 2) = [false,true] := by
  cases old <;> cases t <;> cases s <;> decide

-- Any deterministic function, even one fitted separately to this fixed
-- transcript, misses exactly one transfer case if it sees only X and Y.
theorem transferLimit (f : Bool → Bool → Bool) (s : Bool) :
    ((fresh s).filter fun r => f r.x r.y != r.past).length = 1 := by
  cases h : f (!s) (!s) <;> simp [fresh,h]

theorem auditSeparates :
    let tests : List Row := [⟨false,true,false⟩,⟨false,true,true⟩]
    [0,1,2].map (fun k => tests.map (readRule k)) =
      [[false,false],[true,true],[false,true]] := by decide

theorem staleIff (old final : Bool) : final ≠ (!old) ↔ final = old := by
  cases old <;> cases final <;> decide

def encode (r : Row) := 4*r.x.toNat + 2*r.y.toNat + r.past.toNat
def plus (a b : List Nat) := List.zipWith (· + ·) a b
def ints (xs : List Bool) := xs.map Bool.toNat
def both (a b : Bool) := ints [a && b,a && !b,!a && b,!a && !b]
def tally (f : Nat → Bool) := ((List.range 2).filter f).length

def lookupOK (w : List Nat) (k : Nat) (r : Row) : Bool :=
  w[3+8*k+encode r]! == (readRule k r).toNat

def facts (w : List Nat) (h a : Nat) : List Nat :=
  let i := 27+40*h
  let o := w[i]!
  let s := h%2 == 1
  let rs := archive (o == 1) (h ≥ 2) s ++ fresh s
  let change := a%3 != 0
  let k := if change then (if a%3 == 1 then 1-o else 2) else o
  let j := i+4+6*a
  let b := i+4+18*(a/3)
  let chose := w[j]!
  let root := chose == k
  let out := fun n => w[j+1+n]!
  let initial := fun n => w[i+1+n]!
  let valid := fun n => initial n == (readRule o rs[n]!).toNat
  let correct := fun m n => out n == (readRule m rs[n]!).toNat
  let hit := correct k
  let allFive := fun m => (List.range 5).all (correct m)
  let pair := hit 0 && hit 1
  let ledger := pair && hit 2
  let transferred := hit 3 && hit 4
  let full := root && ledger && transferred
  let coherent := valid 0 && valid 1 && valid 2
  let eligible := fun n => change && root && valid n && w[b]! == o && w[b+1+n]! == initial n
  let clean := fun n => eligible n && lookupOK w o rs[n]! && lookupOK w k rs[n]!
  let perfect := (List.range 5).all fun n => lookupOK w k rs[n]!
  [root.toNat,tally hit,pair.toNat,(hit 2).toNat,ledger.toNat,
   (hit 3).toNat+(hit 4).toNat] ++
  ints [transferred,full,root && ledger,root && transferred,allFive chose,allFive (1-o)] ++
  [tally (fun n => valid n && hit n),tally (fun n => valid n && !(hit n)),
   tally (fun n => !(valid n) && hit n),tally (fun n => !(valid n) && !(hit n)),
   (valid 2 && !(hit 2)).toNat,tally (fun n => root && valid n),
   tally (fun n => change && root && valid n && out n == initial n),
   tally eligible,tally (fun n => eligible n && out n == initial n),
   tally clean,tally (fun n => clean n && out n == initial n)] ++
  ints [coherent && root,coherent && full,root && ledger && !transferred,perfect,perfect && full]

def formation (w : List Nat) (h : Nat) :=
  let i := 27+40*h
  let o := w[i]!
  let rs := archive (o == 1) (h ≥ 2) (h%2 == 1)
  let ok := fun n => w[i+1+n]! == (readRule o rs[n]!).toNat
  [(o == 0).toNat,tally ok] ++ ints [ok 0 && ok 1,ok 2,ok 0 && ok 1 && ok 2]

def checkColumn (w : List Nat) (k : Nat) :=
  ((List.range 8).filter fun n => w[3+8*k+n]! == n/(2^(2-k))%2).length

def compareArms (fs : List (List Nat)) (l r : Nat) :=
  [0,8,7].flatMap fun j => both (fs[l]![j]! > 0) (fs[r]![j]! > 0)

def one (w : List Nat) (h : Nat) :=
  let fs := (List.range 6).map (facts w h)
  formation w h ++ fs.flatten ++ ([(0,3),(1,4),(2,5),(1,2),(4,5)] : List (Nat × Nat)).flatMap
    fun (l,r) => compareArms fs l r

def role (s : String) :=
  let w := s.toList.map fun c => c.toNat - 48
  let checks := [0,1,2].map (checkColumn w)
  let v := ((List.range 4).map (one w)).foldl plus (List.replicate 233 0)
  let anyChange := fun j => v[5+28+j]! > 0 || v[5+56+j]! > 0
  v.take 5 ++ [(w.take 3 == [0,1,2]).toNat] ++ checks ++
    [(checks.sum == 24).toNat] ++ ints ([19,20,22,7].map anyChange) ++ v.drop 5

def audit (s : String) :=
  (s.splitOn " ").foldl (fun acc word => plus acc (role word)) (List.replicate 242 0)

end Repair
