import Std
namespace Sovereign

inductive Decision where
  | ask | skip

def advice (d : Decision) (candidate : Option α) : Option α :=
  match d with
  | .ask => candidate
  | .skip => none

def policy (d : Decision) (continueWith : Option α → β) (offer : Option α) : β :=
  continueWith (advice d offer)

theorem decline_noninterference (f : Option α → β) (x y : Option α) :
    policy .skip f x = policy .skip f y := rfl

theorem receipt_requires_request (d : Decision) (offer : Option α) (x : α)
    (h : advice d offer = some x) : d = .ask ∧ offer = some x := by
  cases d <;> simp_all [advice]

-- Lexicographic permutations of DEF, then UNK at index 6.
def rotate (cab : Bool) (i : Nat) : Nat :=
  let table := if cab then [4,2,5,0,3,1,6] else [3,5,1,4,0,2,6]
  table[i]?.getD 7

theorem no_literal_copy (cab : Bool) (i : Fin 6) :
    rotate cab i.val ≠ i.val := by
  revert cab i
  decide

theorem rotation_is_reversible (cab : Bool) (i : Fin 7) :
    rotate (!cab) (rotate cab i.val) = i.val := by
  revert cab i
  decide

theorem abstention_preserved (cab : Bool) : rotate cab 6 = 6 := by
  cases cab <;> decide

theorem budget (requests : Nat) (h : requests ≤ 144) :
    576 ≤ 4 * 144 + 4 * requests ∧ 4 * 144 + 4 * requests ≤ 1152 := by omega

def arm (kind ask target foil start goal base edit last : Nat) : List Nat :=
  let hit := last == goal
  let chosen := ask == 1 && edit == foil
  [edit == target, hit, hit && kind == 1, hit && kind == 2, hit && kind == 0,
   edit == target && !hit, hit && base != goal, !hit && base == goal,
   chosen, chosen && start != foil, edit == last && last != 6].map Bool.toNat

def score (word : String) : List Nat :=
  match word.toList.map (fun ch => ch.toNat - '0'.toNat) with
  | [k,q,o,t,f,x,r,s,a,b,c,d] =>
    let goal := rotate (o == 1) t
    let measure := arm k (q % 2) t f x goal s
    [1, q % 2, (x == t).toNat, (q % 2 == 1 && x != t).toNat, (q == 3).toNat,
     (q % 2 == 1 && b == goal && d == goal).toNat] ++
      measure r s ++ measure a b ++ measure c d
  | _ => []

def audit (words : String) : List Nat :=
  (words.splitOn " ").foldl (fun acc word => List.zipWith (· + ·) acc (score word))
    (List.replicate 39 0)
end Sovereign
