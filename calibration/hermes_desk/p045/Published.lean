namespace Public
open Rupture

def trial (xs : List Char) (i : Nat) := (xs.drop (4*i)).take 4

def estimate (r : List Char) (j : Nat) : Char :=
  let a := atChar r 0 == '1'
  let b := atChar r 1 == '1'
  let u := atChar r 2 == '1'
  let v := atChar r 3 == '1'
  if [a,b,a != b,a == b,u,v,!u,!v][j]?.getD false then '1' else '0'

def eight := List.range 8
def key (s : String) : Bool :=
  let xs := s.toList
  let rows := eight.map (trial xs)
  let y := (xs.drop 32).take 8
  let held := eight.map (trial (xs.drop 40))
  let old := atChar xs 72
  let g := atChar xs 73
  let k := family old g
  let predict := fun (j : Nat) => rows.map fun r => estimate r j
  let matchesAll := eight.filter (fun j => predict j == y)
  let gold := match matchesAll with
    | [] => '9'
    | [i] => Char.ofNat (48+i)
    | _ => '8'
  let mistakes := (List.zip (predict (if old == '0' then 0 else 1)) y).countP
    (fun pair => pair.1 != pair.2)
  let split := fun (n : Nat) => eight.any fun i => eight.any fun j =>
    (trial xs i).take n == (trial xs j).take n && y[i]? != y[j]?
  xs.length == 74 && g == gold && y.count '1' == 4 &&
    mistakes == (if k == 0 then 0 else 4) &&
    (if k == 5 then split 4 else if k == 4 then matchesAll.length == 2
     else (rows ++ held).eraseDups.length == 16 &&
       (eight.map fun j => held.map fun r => estimate r j).eraseDups.length == 8 &&
       split 2 == (k == 3))

def panelOK (data : String) : Bool :=
  let items := data.splitOn " "
  items.length == 216 && items.all key &&
    (List.range 6).all fun k => items.countP (fun w =>
      family (atChar w.toList 72) (atChar w.toList 73) == k) == 36

theorem answer_key : panelOK panel = true := by native_decide

def paired (a b : List Char) : Bool :=
  let swapped := fun (x y : List Char) =>
    eight.all fun j =>
      let u := trial x j
      trial y j == [atChar u 1, atChar u 0, atChar u 3, atChar u 2]
  swapped a b && swapped (a.drop 40) (b.drop 40) &&
    (a.drop 32).take 8 == (b.drop 32).take 8 && atChar a 72 != atChar b 72 &&
    family (atChar a 72) (atChar a 73) == family (atChar b 72) (atChar b 73)

def controls (data : String) : Bool :=
  let items := (data.splitOn " ").map String.toList
  let twins := (List.range 108).map fun i =>
    (items[2*i]?.getD [], items[2*i+1]?.getD [])
  let score := fun (t : Char) => twins.countP fun x =>
    atChar x.1 73 == t && atChar x.2 73 == t
  twins.all (fun x => paired x.1 x.2) && score '8' == 18 &&
    (List.range 10).all fun j => score (Char.ofNat (48+j)) ≤ 18

theorem mirrored_baseline : controls panel = true := by native_decide

def n (row col : Nat) := ((cells[row]?).getD [])[col]?.getD 0
def total (arm col : Nat) := ((List.range 6).map fun j => n (6*arm+j) col).sum
def triples (col : Nat) := (List.range 3).map fun i => total i col
def outcome := total 0 2 > 18 && (List.range 6).all fun i => n i 2 > 0

def consistent (i : Nat) : Bool :=
  let h := n i 1
  let both := n i 2
  let ref := refHits[i%6]?.getD 0
  let joint := n i 3
  let raw := n (i%6) 1
  2*both ≤ h && h ≤ 18+both && h ≤ n i 0 && n i 0 ≤ 36 &&
  joint ≤ min ref h && h+ref ≤ joint+36 &&
  h + n i 5 == raw + n i 4 && raw + n i 4 ≤ 36 && n i 4 ≤ h

theorem accounting : 792 ≤ calls ∧ calls ≤ 1224 ∧ calls ≤ tokens ∧
    cells.length = 18 ∧ (List.range 18).all consistent = true := by native_decide

theorem measured : calls = 823 ∧ tokens = 138849 ∧
    triples 0 = [38, 36, 39] ∧ triples 1 = [38, 36, 39] ∧
    triples 2 = [15, 12, 13] ∧ triples 3 = [0, 0, 0] ∧
    refHits.sum = 2 := by native_decide

theorem decision : outcome = false := by native_decide
end Public
