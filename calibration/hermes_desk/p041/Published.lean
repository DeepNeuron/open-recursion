import Std
namespace Published

def entry (i j : Nat) : Nat := (arms[i]?.getD [])[j]?.getD 0

def requests := totals[2]?.getD 0

def gate : Bool :=
  match totals with
  | [n,calls,q,initial,wrong,first,both] =>
    n == 144 && q ≤ n && calls == 4*n + 4*q &&
    wrong ≤ q && wrong + initial ≤ n && q ≤ wrong + initial &&
    first ≤ 72 && first ≤ q && q ≤ first + 72 &&
    both ≤ q && both ≤ entry 1 1 && both ≤ entry 2 1
  | _ => false

def valid (r : List Nat) : Bool :=
  match r with
  | [edit,last,unique,amb,inc,lost,gain,harm,foil,fresh,copies] =>
    unique ≤ 108 && amb ≤ 18 && inc ≤ 18 && unique + amb + inc == last &&
    lost ≤ edit && edit ≤ lost + last && last + lost ≤ 144 &&
    gain + harm ≤ requests && harm ≤ entry 0 1 && gain + entry 0 1 ≤ 144 &&
    last + harm == entry 0 1 + gain && fresh ≤ foil && foil ≤ requests &&
    edit + foil ≤ 144 && copies ≤ 144
  | _ => false

def supports : Bool := entry 1 1 > entry 0 1 && entry 2 1 ≥ entry 0 1

theorem accounting : gate = true ∧ arms.length = 3 ∧ arms.all valid = true ∧
    entry 0 6 = 0 ∧ entry 0 7 = 0 := by native_decide

theorem recorded_budget : requests = 144 ∧ totals[1]? = some 1152 := by native_decide

theorem final_targets : entry 0 1 = 27 ∧ entry 1 1 = 29 ∧ entry 2 1 = 27 := by
  native_decide

theorem paired_changes :
    entry 1 6 = 5 ∧ entry 1 7 = 3 ∧ entry 2 6 = 4 ∧ entry 2 7 = 4 := by
  native_decide

theorem preregistered_comparison : supports = true := by native_decide

-- Secondary diagnostics. The two uncertainty classes contain 18 cases each.
def uncertainty (i : Nat) := entry i 3 + entry i 4

theorem source_of_gain :
    uncertainty 0 = 20 ∧ uncertainty 1 = 24 ∧ uncertainty 2 = 23 ∧
    entry 0 2 = 7 ∧ entry 1 2 = 5 ∧ entry 2 2 = 4 := by native_decide

theorem abstain_only_control :
    (List.range 3).all (fun i => entry i 1 < 18 + 18) = true := by native_decide

theorem overlap :
    totals[6]? = some 27 ∧ totals[6]? = some (entry 2 1) ∧
    entry 2 1 - entry 2 6 = 23 := by native_decide
end Published
