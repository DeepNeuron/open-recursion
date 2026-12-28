
namespace Thickness

-- One unresolved checkpoint if the direct response is wrong, one
-- additional unresolved checkpoint if it is still wrong with advice.
def units (d a : Bool) := if d then 0 else if a then 1 else 2

theorem units_eq (d a n r : Bool) : units d a = effort [d,a,n,r] := by
  cases d <;> cases a <;> rfl

-- A fixed code on both presentations misses exactly one mirrored
-- target twice. It cannot produce a slope by itself.
theorem fixedCode (x : Bool) : units x x + units (!x) (!x) = 2 := by
  cases x <;> decide

def joint (n a b ab : Nat) : Bool :=
  a ≤ n && b ≤ n && ab ≤ a && ab ≤ b && a+b ≤ n+ab

def mirror (hits pairs : Nat) : Bool := 2*pairs ≤ hits && hits ≤ 6+pairs

def burden (v : List Nat) := (12-v[0]!) + v[6]!

def cellOK (v : List Nat) : Bool :=
  let d := v[0]!
  let a := v[1]!
  let n := v[2]!
  let r := v[3]!
  let saved := v[4]!
  let harmed := v[5]!
  let slips := v[7]!
  let reminders := v[8]!
  let lost := v[9]!
  let gained := v[10]!
  let stable := v[11]!
  v.length == 18 && v.all (· ≤ 12) &&
  d+saved == a+harmed && d+saved+v[6]! == 12 && harmed ≤ d && saved ≤ a &&
  slips ≤ a && reminders ≤ a &&
  joint 12 a n (a-slips) && joint 12 a r (a-reminders) &&
  stable+lost+slips == a && stable+gained+reminders == a &&
  stable+lost+gained ≤ a && joint a stable saved v[12]! &&
  (List.range 4).all (fun j => mirror v[j]! v[13+j]!) &&
  mirror stable v[17]! &&
  [14,15,16].all (fun i => v[17]! ≤ v[i]!) &&
  v[14]!+v[15]!+v[16]! ≤ 12+v[17]!

def blockOK (a b x : List Nat) : Bool :=
  x.length == 5 && (List.range 5).all (fun j => joint 6 a[13+j]! b[13+j]! x[j]!) &&
  [1,2,3].all (fun i => x[4]! ≤ x[i]!) && x[1]!+x[2]!+x[3]! ≤ 12+x[4]!

def contrastOK (lo hi m : List Nat) : Bool :=
  m.length == 7 && m[0]!+m[1]!+m[2]! == 12 &&
  m[0]! ≤ m[3]! && m[3]! ≤ 2*m[0]! && m[2]! ≤ m[4]! && m[4]! ≤ 2*m[2]! &&
  burden lo + m[3]! == burden hi + m[4]! &&
  m[5]! ≤ m[0]! && m[6]! ≤ m[2]! &&
  lo[0]! + m[6]! == hi[0]! + m[5]! &&
  m[5]! ≤ lo[0]! && lo[0]! + m[6]! ≤ 12

def priceOK (p : List Nat) : Bool :=
  p.length == 6 && joint 12 p[0]! p[1]! p[2]! &&
  (List.range 3).all (fun j => mirror p[j]! p[j+3]!) &&
  joint 6 p[3]! p[4]! p[5]!

def endpointOK (ms : List (List Nat)) (j someRoles bothRoles : Nat) : Bool :=
  let a := ms[1]![j]!
  let b := ms[3]![j]!
  bothRoles ≤ someRoles && bothRoles ≤ a && bothRoles ≤ b &&
  a+b ≤ 2*(someRoles+bothRoles) && someRoles+bothRoles ≤ a+b

def consistent (roles : List Nat) (cs xs ms ps : List (List Nat)) : Bool :=
  roles.length == 9 && roles.all (· ≤ 6) && cs.length == 24 && cs.all cellOK &&
  xs.length == 12 && ms.length == 8 && ps.length == 4 && ps.all priceOK &&
  (List.range 12).all (fun i => blockOK cs[2*i]! cs[2*i+1]! xs[i]!) &&
  (List.range 8).all (fun i =>
    let j := 6*(i/2) + i%2
    contrastOK cs[j]! cs[j+4]! ms[i]!) &&
  endpointOK ms 0 roles[1]! roles[3]! && endpointOK ms 2 roles[2]! roles[4]! &&
  xs.all (fun x => x[0]! ≤ roles[5]! && x[4]! ≤ roles[6]!) &&
  roles[5]! ≤ (xs.map fun x => x[0]!).sum && roles[6]! ≤ (xs.map fun x => x[4]!).sum &&
  ps.all (fun p => roles[7]! ≤ p[3]! && roles[8]! ≤ p[4]!) &&
  (ps.map fun p => p[3]!).sum ≤ 18 + roles[7]! &&
  (ps.map fun p => p[4]!).sum ≤ 18 + roles[8]!

def series (cs : List (List Nat)) (offset : Nat) := (List.range 3).map fun i =>
  burden cs[offset+2*i]! + burden cs[offset+6+2*i]!

def ordered (x : List Nat) : Bool := x[0]! ≤ x[1]! && x[1]! ≤ x[2]! && x[0]! < x[2]!
def linearRise (x : List Nat) : Bool := ordered x && 2*x[1]! == x[0]! + x[2]!

-- Exact positive proportional increments imply the weaker registered trend.
theorem stronger (x : List Nat) (h : linearRise x = true) : ordered x = true :=
  (Bool.and_eq_true _ _ |>.mp h).1

end Thickness

namespace Thickness

-- Supplementary structural result. Any sufficient memory must separate
-- the two histories at each fixed present, even with arbitrary state type.
theorem memoryNecessary {S : Type} (encode : Bool → Bool → Bool → S)
    (readout : Bool → Bool → S → Bool)
    (correct : ∀ x y past, readout x y (encode x y past) = past)
    (x y : Bool) : encode x y false ≠ encode x y true := by
  intro same
  have h := correct x y false
  rw [same, correct] at h
  contradiction

-- One bit suffices, and duplicating present-only records any number of
-- times cannot replace it. The list may encode arbitrary current features.
theorem memorySufficient :
    ∃ (encode : Bool → Bool → Bool → Bool) (readout : Bool → Bool → Bool → Bool),
      ∀ x y past, readout x y (encode x y past) = past :=
  ⟨fun _ _ past => past, fun _ _ stored => stored, by intros; rfl⟩

theorem copiesCannotReplaceMemory {R : Type} (archive : Bool → Bool → List R) :
    ¬ ∃ readout : Bool → Bool → List R → Bool,
      ∀ x y past, readout x y (archive x y) = past := by
  rintro ⟨readout, h⟩
  exact memoryNecessary (fun x y _ => archive x y) readout h false false rfl

end Thickness

namespace Thickness

def columnTotal (rows : List (List Nat)) (i : Nat) :=
  (rows.map fun row => row[i]!).sum

def totals (rows : List (List Nat)) (n : Nat) :=
  (List.range n).map (columnTotal rows)

end Thickness
