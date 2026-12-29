namespace Repair

-- Column order is the public START, ARM, PAIR order in score.py.
def joint (n a b ab : Nat) : Bool :=
  a ≤ n && b ≤ n && ab ≤ a && ab ≤ b && a+b ≤ n+ab

def paired (hits bothHits : Nat) : Bool :=
  2*bothHits ≤ hits && hits ≤ 24+bothHits

def formationOK (s : List Nat) : Bool :=
  s.length == 14 && s[0]! ≤ 24 && paired s[1]! s[2]! &&
  joint 24 s[2]! s[3]! s[4]! &&
  [5,9,10,11,12,13].all (fun i => s[i]! ≤ 6) &&
  [6,7,8].all (fun i => 8*s[9]! ≤ s[i]! && s[i]! ≤ 48) &&
  s[6]! + s[7]! + s[8]! ≤ 138 + s[9]! &&
  s[12]! ≤ s[11]! && s[11]! ≤ s[10]!

def armOK (s v : List Nat) (kind : Nat) : Bool :=
  let root := v[0]!
  let ledger := v[4]!
  let transfer := v[6]!
  let full := v[7]!
  let eligible := v[19]!
  let stale := v[20]!
  let clean := v[21]!
  let strict := v[22]!
  v.length == 28 && paired v[1]! v[2]! && paired v[5]! transfer &&
  joint 24 v[2]! v[3]! ledger &&
  joint 24 root ledger v[8]! && joint 24 root transfer v[9]! &&
  joint root v[8]! v[9]! full && full + v[25]! == v[8]! &&
  joint 24 root v[10]! full &&
  v[11]! ≤ 24 && (if kind == 1 then joint 24 root v[11]! full else
    (v[11]! + full ≤ 24 && (kind != 2 || (v[11]! ≤ ledger && v[11]! + transfer ≤ 24)))) &&
  v[12]! + v[13]! == s[1]! && v[14]! + v[15]! + s[1]! == 48 &&
  v[12]! + v[14]! == v[1]! && joint 24 s[3]! v[3]! (s[3]!-v[16]!) &&
  v[16]! ≤ s[3]! && joint 48 (2*root) s[1]! v[17]! &&
  (if kind == 0 then v[18]! + eligible == 0 else joint s[1]! v[17]! v[13]! v[18]!) &&
  eligible ≤ v[17]! && joint v[17]! eligible v[18]! stale &&
  joint eligible stale clean strict &&
  joint 24 s[4]! root v[23]! && joint root v[23]! full v[24]! &&
  joint 24 v[26]! full v[27]! && 4*s[9]! ≤ v[26]!

def crossOK (x y : List Nat) (rows : List (List Nat)) : Bool :=
  rows.length == 3 && (List.range 3).all fun i =>
    let r := rows[i]!
    let j := [0,8,7][i]!
    r.length == 4 && r.sum == 24 && r[0]! + r[1]! == x[j]! && r[0]! + r[2]! == y[j]!

def pooled (arms : List (List Nat)) := plus arms[1]! arms[2]!

def covers (seats total capacity : Nat) : Bool :=
  seats ≤ total && total ≤ capacity*seats

def consistent (s : List Nat) (arms : List (List Nat)) (pairs : List (List (List Nat))) : Bool :=
  let indexes : List (Nat × Nat) := [(0,3),(1,4),(2,5),(1,2),(4,5)]
  let t := pooled arms
  formationOK s && arms.length == 6 && pairs.length == 5 &&
  (List.range 6).all (fun i => armOK s arms[i]! (i%3) &&
    arms[i]![19]! ≤ arms[3*(i/3)]![12]! && arms[i]![19]! ≤ 2*arms[3*(i/3)]![0]!) &&
  (List.range 5).all (fun i => crossOK arms[indexes[i]!.1]! arms[indexes[i]!.2]! pairs[i]!) &&
  covers s[10]! t[19]! 16 && covers s[11]! t[20]! 16 &&
  covers s[12]! t[22]! 16 && covers s[13]! t[7]! 8

inductive Verdict where
  | supports | refutes | inconclusive
  deriving DecidableEq

def decidePanel (arms : List (List Nat)) : Verdict :=
  let t := pooled arms
  if t[19]! == 0 then .inconclusive else if t[20]! > 0 then .supports else .refutes

end Repair

namespace Repair

-- Supplementary inference from paired margins, after collection.
-- Fix one history. Both audit branches query the very same five rows.
structure Trace where
  old : Bool
  t : Bool
  s : Bool
  revisionCode : Nat
  expansionCode : Nat
  revision : List Bool
  expansion : List Bool

def rival (x : Trace) :=
  (archive x.old x.t x.s ++ fresh x.s).map (readRule (!x.old).toNat)

def revLedger (x : Trace) : Bool :=
  x.revision.take 3 == (archive x.old x.t x.s).map (readRule (!x.old).toNat)

def expLedger (x : Trace) : Bool :=
  x.expansion.take 3 == (archive x.old x.t x.s).map (readRule 2)

def pairedPass (x : Trace) : Bool :=
  x.revisionCode == (!x.old).toNat && x.expansionCode == 2 && revLedger x && expLedger x

def sameOutputs (x : Trace) : Bool := pairedPass x && x.revision == x.expansion

theorem rivalPrefix (x : Trace) :
    (rival x).take 3 = (archive x.old x.t x.s).map (readRule 2) := by
  rw [← indistinguishable x.old]
  simp [rival,archive]

theorem bound (x : Trace) :
    (pairedPass x).toNat + (x.revision == rival x).toNat + (x.expansion == rival x).toNat ≤
    (sameOutputs x).toNat + (revLedger x).toNat + (expLedger x).toNat := by
  have hr : (x.revision == rival x).toNat ≤ (revLedger x).toNat := by
    by_cases h : x.revision = rival x
    · simp [revLedger,h,rivalPrefix,indistinguishable]
    · simp [beq_eq_false_iff_ne.mpr h]
  have he : (x.expansion == rival x).toNat ≤ (expLedger x).toNat := by
    by_cases h : x.expansion = rival x
    · simp [expLedger,h,rivalPrefix]
    · simp [beq_eq_false_iff_ne.mpr h]
  cases hp : pairedPass x with
  | false => simp [sameOutputs,hp]; omega
  | true =>
    have hl := hp
    simp only [pairedPass,Bool.and_eq_true] at hl
    have ha := hl.1.2
    have hb := hl.2
    rw [ha,hb]
    by_cases h : x.revision = x.expansion
    · rw [ha] at hr
      rw [hb] at he
      simp [sameOutputs,hp,h] at *
      omega
    · simp [sameOutputs,hp,beq_eq_false_iff_ne.mpr h]
      by_cases a : x.revision = rival x
      · have b : x.expansion ≠ rival x := fun e => h (a.trans e.symm)
        simp [a,beq_eq_false_iff_ne.mpr b]
      · simp [beq_eq_false_iff_ne.mpr a]
        rw [hb] at he
        simp at he
        omega

def cnt (xs : List Trace) (pred : Trace → Bool) :=
  (xs.map fun x => (pred x).toNat).sum

theorem matchedBounds (xs : List Trace) :
    cnt xs sameOutputs ≤ cnt xs pairedPass ∧
    cnt xs pairedPass + cnt xs (fun x => x.revision == rival x) +
      cnt xs (fun x => x.expansion == rival x) ≤
    cnt xs sameOutputs + cnt xs revLedger + cnt xs expLedger := by
  induction xs with
  | nil => simp [cnt]
  | cons x xs ih =>
    have h := bound x
    have k : (sameOutputs x).toNat ≤ (pairedPass x).toNat := by
      cases e : pairedPass x <;> simp [sameOutputs,e]
      cases e' : x.revision == x.expansion <;> decide
    simp only [cnt,List.map_cons,List.sum_cons] at ih ⊢
    omega

-- The hypothesis of this implication is checked on the released margins.
-- There is no assumption that a correct code entails any understanding.
theorem forcedAgreement (xs : List Trace)
    (a : cnt xs revLedger = cnt xs (fun x => x.revision == rival x))
    (b : cnt xs expLedger = cnt xs (fun x => x.expansion == rival x)) :
    cnt xs sameOutputs = cnt xs pairedPass := by
  have h := matchedBounds xs
  omega

end Repair
