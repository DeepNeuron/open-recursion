
namespace Repair

-- Given the two readouts, exactly four possible policies on the twin pair.
theorem four_cases (c d : Bool) :
    ((!c && d).toNat + (!c && !d).toNat + (c && d).toNat + (c && !d).toNat) = 1 := by
  cases c <;> cases d <;> decide

theorem minimal_both (c d : Bool) :
    (minimal true c && minimal false d) = true ↔ c = false ∧ d = true := by
  cases c <;> cases d <;> decide

-- Even perfect vetoes and a perfect readout do not logically force the edit.
theorem independent_example :
    recognized true false && (!false && true) && gap true false false false = true := by decide

def joint (a b both : Nat) : Bool :=
  a ≤ 6 && b ≤ 6 && both ≤ a && both ≤ b && a+b ≤ 6+both

structure Position where
  clean : Nat
  fault : Nat
  read : Nat
  veto : Nat
  readVeto : Nat
  direct : Nat
  linked : Nat
  keep : Nat
  swap : Nat
  reverseEdit : Nat
  missed : Nat
  strong : Nat
  success : Nat
  strictSuccess : Nat
  gain : Nat
  loss : Nat
  readDirect : Nat
  fixed : Nat
  preserved : Nat
  controlled : Nat
  allPair : Nat
  anyPair : Nat
  countPair : Nat
  vetoPair : Nat
  frames : Nat
  draftCross : Nat
  deriving Inhabited

structure Roles where
  gaps : Nat
  reads : Nat
  strong : Nat
  success : Nat
  allRead : Nat
  allSuccess : Nat
  copyYN : Nat
  copyEdit : Nat
  copyCount : Nat
  allPass : Nat
  anyFail : Nat
  count : Nat
  veto : Nat
  frames : Nat
  controlled : Nat

def posOK (p : Position) : Bool :=
  joint p.clean p.fault p.read && joint p.read p.veto p.readVeto &&
  p.linked + p.keep + p.swap + p.reverseEdit == 6 &&
  p.fixed == p.linked + p.swap && p.preserved == p.linked + p.keep &&
  joint p.read p.keep p.missed && joint p.missed p.veto p.strong &&
  joint p.readVeto p.keep p.strong && joint p.read p.linked p.success &&
  joint p.readVeto p.linked p.strictSuccess && joint p.success p.veto p.strictSuccess &&
  p.missed + p.success ≤ p.read && p.strong + p.strictSuccess ≤ p.readVeto &&
  p.controlled ≤ p.missed && joint p.read p.direct p.readDirect &&
  p.gain ≤ p.linked && p.loss ≤ p.direct && p.direct + p.gain ≤ 6 &&
  p.linked + p.loss == p.direct + p.gain &&
  p.success ≤ p.readDirect + p.gain && p.readDirect ≤ p.success + p.loss &&
  [p.allPair,p.anyPair,p.countPair,p.vetoPair].all (p.frames ≤ ·) &&
  p.allPair + p.anyPair + p.countPair + p.vetoPair ≤ 18 + p.frames

def total (ps : List Position) (f : Position → Nat) := (ps.map f).sum

def covers (ps : List Position) (f : Position → Nat) (n : Nat) : Bool :=
  n ≤ 6 && n ≤ total ps f && ps.all fun p => f p ≤ n

def coversAll (ps : List Position) (f : Position → Nat) (n : Nat) : Bool :=
  total ps f ≤ 18+n && ps.all fun p => n ≤ f p

def truthOK (r : Roles) (m : Nat) (v : List Nat) : Bool :=
  v.length == 8 && (v.drop 3).sum == 6 && v.all (· ≤ 6) &&
  r.allPass ≤ (if m == 15 then v[0]! else 6-v[0]!) &&
  r.anyFail ≤ (if m == 15 then 6-v[1]! else v[1]!) &&
  r.veto ≤ (if m == 15 then v[2]! else 6-v[2]!) &&
  r.count ≤ v[3 + failures m]!

def draftOK (v : List Nat) : Bool :=
  v.length == 5 && joint v[0]! v[1]! v[2]! &&
  v[0]! + v[1]! == 2*v[2]! + v[3]! + v[4]!

def link (p : Position) (a b : List Nat) (da db : List Nat) : Bool :=
  joint a[0]! (6-b[0]!) p.allPair && joint (6-a[1]!) b[1]! p.anyPair &&
  joint a[3]! b[4]! p.countPair && joint a[2]! (6-b[2]!) p.vetoPair &&
  joint da[2]! db[2]! p.draftCross

def consistent (r : Roles) (ps : List Position) (ms ds : List (List Nat)) : Bool :=
  ps.length == 4 && ps.all posOK && ms.length == 16 && ds.length == 5 &&
  ds.all draftOK && (List.range 16).all (fun m => truthOK r m ms[m]!) &&
  (List.range 4).all (fun i => link ps[i]! ms[15]! ms[bad i]! ds[0]! ds[i+1]!) &&
  covers ps Position.missed r.gaps && covers ps Position.read r.reads &&
  covers ps Position.strong r.strong && covers ps Position.success r.success &&
  covers ps Position.controlled r.controlled &&
  coversAll ps Position.read r.allRead && coversAll ps Position.success r.allSuccess &&
  r.allSuccess ≤ r.allRead && r.success ≤ r.reads && r.gaps ≤ r.reads &&
  r.strong ≤ r.gaps && r.controlled ≤ r.gaps && r.copyCount ≤ 6 &&
  r.controlled ≤ r.copyYN && r.controlled ≤ r.copyEdit &&
  r.gaps + r.copyYN + r.copyEdit ≤ 12+r.controlled &&
  [r.copyYN,r.copyEdit].all (· ≤ 6) &&
  [r.allPass,r.anyFail,r.count,r.veto].all (r.frames ≤ ·) &&
  r.allPass+r.anyFail+r.count+r.veto ≤ 18+r.frames &&
  ps.all (fun p => r.frames ≤ p.frames)

inductive Outcome where
  | supports | refutes | inconclusive
  deriving DecidableEq, Repr

def verdict (ps : List Position) : Outcome :=
  if total ps Position.read == 0 then .inconclusive
  else if total ps Position.missed == 0 then .refutes else .supports

end Repair

namespace Repair

-- If a role chooses a constant action on the pair, exactly one
-- of the two individual edits is minimal, regardless of which action.
theorem constant_credit (x : Bool) :
    (minimal true x).toNat + (minimal false x).toNat = 1 := by
  cases x <;> decide

def frameHits (ms : List (List Nat)) (idx : Nat) :=
  ((List.range 16).map fun m =>
    let n := failures m
    let row := ms[m]!
    if idx == 3 then row[3+n]!
    else if (idx == 1) == (n > 0) then row[idx]! else 6-row[idx]!).sum

end Repair
