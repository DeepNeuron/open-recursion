import Std
namespace Localize

-- A correct cascade for six deterministic tasks. The later tasks
-- receive the model's preceding output rather than a corrected answer.
def chain (steps : List (α → α)) (input : α) : List α :=
  match steps with
  | [] => []
  | f :: fs => f input :: chain fs (f input)

def aligned (steps : List (α → α)) (gold : List α) (input : α) : Prop :=
  match steps, gold with
  | [], [] => True
  | f :: fs, x :: xs => f input = x ∧ aligned fs xs x
  | _, _ => False

theorem correct_links (steps : List (α → α)) (gold : List α) (start : α)
    (h : aligned steps gold start) : chain steps start = gold := by
  induction steps generalizing start gold with
  | nil => cases gold <;> simp_all [aligned, chain]
  | cons f fs ih =>
    cases gold with
    | nil => simp [aligned] at h
    | cons x xs =>
      simp only [aligned] at h
      simp only [chain, h.1, ih xs x h.2]

def value (works : Bool) (fee : Int) : Int := (if works then 6 else 0) - fee

theorem unique_best (a b cheap : Bool) :
    let x := value a (if cheap then 1 else 3)
    let y := value b (if cheap then 3 else 1)
    (x > y ∧ x > 0) ∨ (y > x ∧ y > 0) ∨ (0 > x ∧ 0 > y) := by
  revert a b cheap
  decide

theorem identifiable (zero one : Bool) :
    (zero ≠ one) ↔ (∀ u v : Bool, (if u then one else zero) = (if v then one else zero) → u = v) := by
  revert zero one
  decide

def row (word : String) : List Nat :=
  let digits := word.toList
  let gold := digits.take 6
  let isolated := (digits.drop 6).take 6
  let staged := (digits.drop 12).take 6
  let eqs := fun xs => List.zipWith (· == ·) gold xs
  let alone := eqs isolated
  let linked := eqs staged
  let paid := gold[3]? != some '2'
  let limit := if paid then 6 else 4
  let runLength := ((linked.take limit).takeWhile id).length
  let first := if runLength == limit then 6 else runLength
  let dr := digits[18]? == gold[3]?
  let cr := staged[3]? == gold[3]?
  let direct := dr && digits[19]? == gold[5]?
  let cascade := cr && staged[5]? == gold[5]?
  let perfect := paid && alone.all id
  alone.map Bool.toNat ++ ((List.range 7).map fun i => (first == i).toNat) ++
    [perfect, perfect && !direct, dr, cr, direct, cascade,
     cascade && !direct, direct && !cascade, direct && paid, cascade && paid,
     cascade && first < 6, digits[18]? == some '2', staged[3]? == some '2',
     dr && paid && digits[19]? == some '2', cr && paid && staged[5]? == some '2'].map Bool.toNat

def audit (words : String) : List Nat :=
  (words.splitOn " ").foldl (fun acc w => List.zipWith (· + ·) acc (row w))
    (List.replicate 28 0)
end Localize
