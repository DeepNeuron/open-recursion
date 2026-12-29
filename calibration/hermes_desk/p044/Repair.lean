import Std
namespace Repair

-- A replacement at a deterministic boundary with an unchanged value
-- cannot create a gain. Earlier steps are not replayed with the answer key.
theorem unchanged {α β : Type} (suffix : α → β) (actual corrected : α)
    (h : actual = corrected) : suffix actual = suffix corrected := congrArg suffix h

theorem paired (old new : Bool) :
    old.toNat + (new && !old).toNat = new.toNat + (old && !new).toNat := by
  cases old <;> cases new <;> decide

-- The incumbent has 2^m times the prior weight. Frequencies have a
-- common denominator, which cancels in both weighted comparisons.
theorem crossing (m b : Nat) :
    2^m * 1 < 1 * 2^b ↔ m < b := by
  simp only [Nat.one_mul, Nat.mul_one]
  exact Nat.pow_lt_pow_iff_right (by decide : 1 < 2)

theorem rare_neutral (old alt frequency : Nat) (h : alt < old) (hf : 0 < frequency) :
    alt * frequency < old * frequency := Nat.mul_lt_mul_of_pos_right h hf

def repair (word : List Char) (i : Nat) : List Nat :=
  let gold := word.take 6
  let natural := (word.drop 6).take 6
  let branch := (word.drop (6*(i+1))).take 6
  let wins := fun (x : List Char) => x[3]? == gold[3]? && x[5]? == gold[5]?
  let a := wins natural
  let b := wins branch
  let clean := b && branch.drop i == gold.drop i
  if gold[3]? == some '2' then [0,0,0,0,0,(branch[3]? == some '2').toNat]
  else [b,b && !a,a && !b,clean && !a,clean,false].map Bool.toNat

def evidence (word : List Char) (i : Nat) : List Nat :=
  let heavy := i ≥ 3
  let mass := if heavy then '4' else '2'
  let old := word[43]?
  let shift := fun (j : Nat) => word[45+4*(i%3)+j]? != old
  let a := shift 0
  let b := shift 1
  let c := shift 2
  let d := shift 3
  let err := a.toNat + b.toNat + (c == decide heavy).toNat + (!d).toNat
  let retreat := (a && !b) || (b && !c) || (c && !d)
  if word[42]? != some mass || word[44]? != old then List.replicate 16 0
  else [1,a.toNat,b.toNat,c.toNat,d.toNat,err,retreat.toNat,(err == 0).toNat,
        (d && !a).toNat,(a && !d).toNat,(word[57]? != old).toNat,
        (a && b && c && d).toNat, (!a && b && c && d).toNat,
        (!b && c && d).toNat, (!c && d).toNat, (!d).toNat]

def audit (data : String) : List Nat :=
  (data.splitOn " ").foldl (fun acc s =>
    let t := s.toList
    let xs := (List.range 6).flatMap (repair t) ++ (List.range 6).flatMap (evidence t)
    List.zipWith (· + ·) acc xs) (List.replicate 132 0)
end Repair
