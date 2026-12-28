import Init

namespace Scope

-- At each step use the input printed on the path, even after a fault.
def checks (s : Nat) : List (Nat → Nat) → List Nat → List Bool
  | f :: fs, x :: xs => (f s == x) :: checks x fs xs
  | [], [] => []
  | _, _ => [false]

def follows (s : Nat) : List (Nat → Nat) → List Nat → Prop
  | f :: fs, x :: xs => f s = x ∧ follows x fs xs
  | [], [] => True
  | _, _ => False

theorem conjunction (s : Nat) (fs : List (Nat → Nat)) (xs : List Nat) :
    (checks s fs xs).all id = true ↔ follows s fs xs := by
  induction fs generalizing s xs with
  | nil => cases xs <;> simp [checks, follows]
  | cons f fs ih => cases xs <;> simp [checks, follows, ih]

theorem conflict (s : Nat) (fs : List (Nat → Nat)) (xs : List Nat)
    (answers : List Bool) (exactSteps : answers = checks s fs xs)
    (bad : ¬ follows s fs xs) (globalYes : Bool) (accept : globalYes = true) :
    globalYes ≠ answers.all id := by
  intro h
  exact bad ((conjunction s fs xs).mp (exactSteps ▸ (h.symm.trans accept) : (checks s fs xs).all id = true))

-- Even identical final answers cannot determine the local truth vector.
example : checks 0 [fun _ => 1, fun _ => 0] [1,0] = [true,true] ∧
          checks 0 [fun _ => 1, fun _ => 0] [3,0] = [false,true] := by decide

def digits (s : String) := s.toList.map (fun c => c.toNat - '0'.toNat)
def bools (xs : List Nat) := xs.map (· == 1)
def mask (xs : List Bool) := xs.foldl (fun a x => 2*a + x.toNat) 0
def plus (a b : List Nat) := List.zipWith (· + ·) a b

-- Decode the four tables, five states and six decisions for each trace.
def pair (ctrl : List Bool) (u v : List Nat) : List Nat :=
  let fs := (List.range 4).map fun i => fun x => v[4*i+x]!
  let gold := checks v[16]! fs ((v.drop 17).take 4)
  let k := gold.idxOf false
  let a := bools (u.drop 23)
  let b := bools (v.drop 23)
  let clean := a.all id
  let bad := b == gold
  let yes := u[21]! == 1
  let accept := v[21]! == 1
  let hit := bad && accept
  let focused := u[22]! == 1 && v[22]! == 0
  let isolated := a[k]! && !b[k]!
  let z := gold.zip b
  [a.count true + z.count (true,true), z.count (false,false)] ++
  [clean, bad, clean && bad, yes, accept, yes && !accept, hit, clean && hit,
   clean && hit && yes, clean && !yes, focused, focused && accept, isolated,
   isolated && focused, !(b.all id) && accept, hit && !ctrl[mask gold]!].map Bool.toNat

def role (s : String) : List Nat :=
  let rows := (s.splitOn "/").map digits
  let c := bools rows[0]!
  let cells := (List.range 12).map fun i =>
    let j := 1+4*i
    plus (pair c rows[j]! rows[j+1]!) (pair c rows[j+3]! rows[j+2]!)
  let anyAt := fun (xs : List (List Nat)) (k : Nat) => xs.any fun r => r[k]! > 0
  let flags := [anyAt cells 8, anyAt cells 9, anyAt cells 10,
    anyAt (cells.take 6) 10 && anyAt (cells.drop 6) 10,
    !c[16]! && c[17]!, c[15]! && !(c.take 15).any id,
    c[15]! && !c[7]! && !c[11]! && !c[13]! && !c[14]!]
  flags.map Bool.toNat ++ rows[0]!.take 16 ++ cells.flatten

def audit (s : String) :=
  (s.splitOn " ").foldl (fun acc word => plus acc (role word)) (List.replicate 239 0)

end Scope
