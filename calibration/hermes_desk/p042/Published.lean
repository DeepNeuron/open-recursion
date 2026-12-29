import Std
namespace Published

-- Public accounting uses only fixed margins. Row order is masked, feedback,
-- reversed and noask. Each row follows score.FIELDS.
def entry (i j : Nat) : Int := (rows[i]?.getD [])[j]?.getD 0

def oracle := totals[2]?.getD 0

def panel : Bool :=
  match totals with
  | [n,calls,upper,self,ask,left,right,wait] =>
    n == 144 && calls ≥ 816 && calls ≤ 1680 &&
    576 ≤ upper && upper ≤ 612 && self == 16*(upper-576)-576 &&
    ask == 252 && left == 144 && right == 144 && wait == 0
  | _ => false

def valid (row : List Int) : Bool :=
  match row with
  | [route,real,fee,opt,own,ask,l,r,wait,ok,bad,defer,waste,sw] =>
    let paid := ask+l+r
    (row.drop 2).all (fun x => 0 ≤ x) && own+paid+wait == 144 && opt ≤ 144 &&
    paid ≤ fee && fee ≤ 3*paid && (fee-paid)%2 == 0 && waste ≤ paid &&
    ok+bad+defer == 288 && 2*wait ≤ defer && defer ≤ 2*(wait+paid) &&
    real == 3*ok-5*bad-fee && real ≤ route && route ≤ oracle &&
    sw ≤ 18 && sw ≤ ask && sw ≤ l+r
  | _ => false

def comparators := [entry 0 0, entry 2 0, entry 3 0] ++ totals.drop 3
def supports := comparators.all fun other => entry 1 0 > other

theorem accounting : panel = true ∧ rows.length = 4 ∧ rows.all valid = true ∧
    entry 3 5 = 0 ∧ comparators.length = 8 := by native_decide

theorem recorded_calls : totals[1]? = some 942 := by native_decide

theorem routing_values :
    entry 0 0 = -108 ∧ entry 1 0 = -108 ∧ entry 2 0 = -108 ∧ entry 3 0 = -144 := by
  native_decide

theorem realized_values :
    entry 0 1 = -288 ∧ entry 1 1 = -288 ∧ entry 2 1 = -288 ∧ entry 3 1 = -288 := by
  native_decide

theorem comparison : supports = false := by native_decide

-- WAIT and UNK each yield two abstained half units per full context.
-- Every SELF response is a committed bit. Equality saturates the upper
-- bound on abstentions, so no paid context can have a committed answer.
def paid (i : Nat) := entry i 5 + entry i 6 + entry i 7

theorem saturated_abstention :
    (List.range 4).all (fun i => paid i == 48 && entry i 8 == 0 &&
      entry i 11 == 2 * (paid i + entry i 8) && entry i 2 == 96) = true := by
  native_decide

-- With no paid answer attempted the routing gap is six points per
-- purchased context that ends with a unique state, including direct clues.
theorem decisive_gaps :
    entry 1 0 - entry 1 1 = 6 * 30 ∧ entry 3 0 - entry 3 1 = 6 * 24 := by
  native_decide

theorem identical_margins :
    rows[0]? = rows[1]? ∧ rows[1]? = rows[2]? ∧ entry 1 13 = 0 := by
  native_decide
end Published
