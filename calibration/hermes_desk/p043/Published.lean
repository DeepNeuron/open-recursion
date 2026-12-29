import Std
namespace Published

-- Independently derive the answer key from the public calibration inputs.
def key (r : List Int) : Bool :=
  match r with
  | [a,b,c,d,x,y,p,q,w,u,v,f,g,s,t,route,mask,last] =>
    let optimal := if s > t && s > 0 then 0 else if t > 0 then 1 else 2
    u == (if a == b then 0 else 1) && v == (if c == d then 0 else 1) &&
    f == (if x == 0 then u else 1-u) && g == (if y == 0 then v else 1-v) &&
    s == 6*f-p && t == 6*g-q && route == optimal &&
    mask == (if route == 2 then 2 else w) && last == mask
  | _ => false

theorem reference : panel.length = 72 ∧ panel.all key = true ∧
    ([0,1,2] : List Int).map (fun k => panel.countP (fun r => r[15]? == some k)) = [27,27,18] ∧
    ([0,1,2] : List Int).map (fun k => panel.countP (fun r => r[17]? == some k)) = [27,27,18] :=
  by native_decide

def n (i : Nat) := counts[i]?.getD 0

def routeOk (route solved paid wait held : Nat) : Bool :=
  paid ≤ solved && paid ≤ 54 && solved+held ≤ route &&
  solved ≤ paid + min wait 18 && route+paid ≤ solved + min 54 (72-wait)

def outcome := n 1 > 0 && n 5 > n 4

theorem accounting : 504 ≤ calls ∧ calls ≤ 936 ∧ first.sum = 72 ∧
    isolated[0]?.getD 0 + first[0]?.getD 0 = 72 ∧
    n 0 ≤ first[6]?.getD 0 ∧ first[6]?.getD 0 + n 10 = n 5 ∧
    n 1 ≤ n 0 ∧ n 1 ≤ n 6 ∧ n 5 + n 7 = n 4 + n 6 ∧
    routeOk (n 2) (n 4) (n 8) (n 11) (n 13) = true ∧
    routeOk (n 3) (n 5) (n 9) (n 12) (n 14) = true := by native_decide

theorem measured_steps : isolated = [20, 20, 4, 27, 26, 37] ∧ first = [52, 15, 3, 2, 0, 0, 0] := by native_decide

theorem observed : calls = 815 ∧ n 0 = 0 ∧ n 1 = 0 ∧
    n 4 = 9 ∧ n 5 = 9 ∧ n 6 = 2 ∧ n 7 = 2 := by native_decide

theorem decision : outcome = false := by native_decide
end Published
