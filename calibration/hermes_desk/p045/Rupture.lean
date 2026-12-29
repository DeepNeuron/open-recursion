import Std
namespace Rupture

-- Two histories with the same present input and different outputs
-- refute every deterministic present-only rule, even outside the menu.
theorem memory_required {X : Type} (f : X → Bool) (now : X) (u v : Bool)
    (h : u ≠ v) : ¬ (f now = u ∧ f now = v) := by
  rintro ⟨a,b⟩
  exact h (a.symm.trans b)

-- For both lag rules (and their inverses), a two-valued state suffices.
theorem bit_suffices (previous inverted : Bool) :
    (if inverted then !previous else previous) = xor previous inverted := by
  cases previous <;> cases inverted <;> decide

theorem ambiguous {X : Type} (a b : X → Bool) (x : X) (h : a x ≠ b x) (y : Bool) :
    y ≠ a x ∨ y ≠ b x := by
  by_cases p : y = a x
  · exact Or.inr (fun q => h (p.symm.trans q))
  · exact Or.inl p

def family (inc k : Char) : Nat :=
  if k == inc then 0 else if k == '0' || k == '1' then 1
  else if k == '2' || k == '3' then 2
  else if k == '8' then 4 else if k == '9' then 5 else 3

def atChar (s : List Char) (i : Nat) : Char := s[i]?.getD '-'

def classify (s : List Char) (i : Nat) := family (atChar s 0) (atChar s (1+i))
def exactAt (s : List Char) (i : Nat) := atChar s (2+i) == atChar s 1
def correctForecast (s : List Char) (i : Nat) :=
  classify s 0 < 4 && (s.drop (13 + 8*i)).take 8 == (s.drop 5).take 8

def single (s : List Char) (i : Nat) : List Nat :=
  let right := exactAt s i
  let raw := exactAt s 0
  let cls := classify s (i+1)
  [cls == classify s 0, right, false, right && correctForecast s (i+1),
   right && !raw, raw && !right, cls == 3].map Bool.toNat

def pair (word : String) : List Nat :=
  let a := word.toList.take 45
  let b := word.toList.drop 45
  let k := classify a 0
  let entry := fun (i : Nat) =>
    let both := (exactAt a i && exactAt b i).toNat
    let totals := List.zipWith (· + ·) (single a i) (single b i)
    List.replicate (7*k) 0 ++ totals.set 2 both ++ List.replicate (7*(5-k)) 0
  let ref := (correctForecast a 0).toNat + (correctForecast b 0).toNat
  (List.range 3).flatMap entry ++ (List.replicate 6 0).set k ref

def audit (data : String) : List Nat :=
  (data.splitOn " ").foldl (fun xs word => List.zipWith (· + ·) xs (pair word))
    (List.replicate 132 0)
end Rupture
