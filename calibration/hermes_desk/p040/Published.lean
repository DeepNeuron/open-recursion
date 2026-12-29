import Std
namespace Published

-- Each pair is repeat then list, in order confirmation, swap, cycle,
-- underdetermined, inconsistent. First-pass resources count once.
def valid (i : Nat) (r : List Nat) : Bool :=
  match r with
  | [n,a,b,c,x,y,z,u,l,q,f,_,_,_] =>
    n == ([18,54,36,18,18][i]?.getD 0)
    && a ≤ n && b ≤ n && c + u == n && x + y + z == c
    && x ≤ a && a + y ≤ n && x + y + l == b && b + z ≤ n
    && (if i < 3 then c + q + f == n
        else q == c && q + f ≤ n && (i == 3 || q + f == n))
  | _ => false

def entry (i j : Nat) := (data[i]?.getD [])[j]?.getD 0

def validPair (k : Nat) : Bool :=
  let i := 2 * k
  valid k (data[i]?.getD []) && valid k (data[i+1]?.getD []) &&
  entry i 1 == entry (i+1) 1 && entry i 11 == entry (i+1) 11

def sumPairs (cost : Nat → Nat) : Nat := ((List.range 5).map cost).sum

def usage := sumPairs fun k =>
  let i := 2 * k
  entry i 11 + entry i 12 + entry i 13 + entry (i+1) 12 + entry (i+1) 13

def primary (arm : Nat) := entry (2+arm) 3 + entry (4+arm) 3

theorem accounting : data.length = 10 ∧ (List.range 5).all validPair = true ∧
    sumPairs (fun k => 5 * entry (2*k) 0) = 720 := by native_decide

theorem observed_totals :
    primary 0 = 1 ∧ primary 1 = 28 ∧ usage = 97744 := by native_decide

theorem primary_comparison : primary 1 > primary 0 := by native_decide
theorem assistance_and_loss :
    entry 3 2 + entry 5 2 = 45 ∧
    entry 3 8 + entry 5 8 = 17 ∧
    entry 3 5 + entry 5 5 = 27 ∧
    entry 3 6 + entry 5 6 = 0 := by native_decide

theorem uncertainty_controls :
    entry 6 9 + entry 7 9 + entry 8 9 + entry 9 9 = 0 ∧
    entry 6 10 + entry 7 10 = 0 ∧
    entry 8 10 = 18 ∧ entry 9 10 = 18 := by native_decide
end Published
