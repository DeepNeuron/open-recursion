import Std
namespace Revision

inductive Guide where
  | invalid | openQuestion | checkEvidence
  deriving DecidableEq

def groupGuide (survivors : Nat) : Guide :=
  match survivors with
  | 0 => .invalid
  | 1 => .checkEvidence
  | _ => .openQuestion

structure Request where
  owner : Bool
  authorized : Bool
  session : Bool
  selfOnly : Bool
  optIn : Bool
  fresh : Bool
  revoked : Bool
  spent : Bool

def release (r : Request) (report : α) : Option α :=
  if r.owner && r.authorized && r.session && r.selfOnly && r.optIn &&
      r.fresh && !r.revoked && !r.spent then some report else none

theorem requires_permission (r : Request) (x : α) (h : release r x ≠ none) :
    r.owner ∧ r.authorized ∧ r.session ∧ r.selfOnly ∧ r.optIn ∧
      r.fresh ∧ r.revoked = false ∧ r.spent = false := by
  unfold release at h
  split at h
  · rename_i ht
    simpa [and_assoc] using ht
  · contradiction

theorem consumed_once (r : Request) (x : α) :
    release {r with spent := true} x = none := by simp [release]

def views (n : Nat) (r : Request) (x : α) := (groupGuide n, release r x)

theorem group_independent (n : Nat) (a b : Request) (x y : α) :
    (views n a x).1 = (views n b y).1 := rfl

-- The clauses are lexicographic in six ternary digits. Compare those digits.
def hamming : Nat → Nat → Nat → Nat
  | 0, _, _ => 0
  | k+1, a, b => (if a % 3 == b % 3 then 0 else 1) + hamming k (a/3) (b/3)

abbrev Table := List (Nat × Nat)

def costs (t : Table) (start witness index : Nat) : Nat × Nat × Nat :=
  t.zipIdx.foldl (fun best entry =>
    let f := entry.1.1
    if f &&& witness != 0 then best else
    let d := hamming 6 index entry.2
    (min best.1 d,
     if f &&& start == f then min best.2.1 d else best.2.1,
     if f == 0 then min best.2.2 d else best.2.2)) (7,7,7)

def census (ts : List Table) : Bool :=
  let ds := ts.flatMap fun t => t.zipIdx.filterMap fun e =>
    if e.1.1 == 0 then none else some (costs t e.1.1 e.1.2 e.2)
  ts.length == 6 && ts.all (fun t => t.length == 729 &&
    t.all fun (f,w) => (f == 0) == (w == 0) && f &&& w == w) &&
  ds.length == 4302 &&
  ds.all (fun (a,b,c) => 0 < a && a ≤ b && b ≤ c && c ≤ 6 &&
    (a == b || (a == 1 && b == 2))) &&
  ds.countP (fun (a,b,_) => a < b) == 834 &&
  ds.countP (fun (_,b,c) => b < c) == 3390

theorem preservation_cost : census panels = true := by native_decide

abbrev Path := Nat × Nat × Nat × Nat × Nat

def breaks (a b : Nat) := (a &&& b != b).toNat

def score (rs : List Path) : List Nat :=
  let fixes := rs.map fun (w,_,a,b,c) => [a,b,c].map (fun f => f &&& w == 0)
  [rs.length, fixes.countP (·.contains true),
   fixes.countP (fun fs => fs == [true,false,true] || fs == [true,false,false] ||
                            fs == [true,true,false] || fs == [false,true,false]),
   fixes.countP (fun fs => fs.getLast? == some false),
   (fixes.flatten.count false),
   (rs.map (fun (_,z,a,b,c) => breaks z a + breaks a b + breaks b c)).sum,
   rs.countP (fun (_,_,_,_,c) => c == 0)]

theorem observed_edits :
    score counts = [36,0,0,36,108,0,0] ∧
    score examples = [36,3,3,35,104,10,0] ∧
    score guarded = [36,36,0,0,0,47,6] := by native_decide

theorem observed_mappings :
    mappings.length = 181 ∧
    mappings.all (fun p => !p.2.isEmpty) = true ∧
    mappings.countP (fun p => p.2.length == 1) = 146 ∧
    mappings.countP (fun p => p.2 == [p.1]) = 29 ∧
    mappings.countP (fun p => p.2.length > 1 && !(p.2.contains p.1)) = 28 := by
  native_decide
end Revision
