import Std

namespace Contact
variable {W : Type}
abbrev State (W : Type) := W → Bool

-- Even arbitrary deterministic binary gates with any number of helper
-- wires cannot protect the first interaction against both outputs failing.
structure Binary (W : Type) where
  left : W
  right : W
  act : State W → State W
  frame : ∀ x i, i ≠ left → i ≠ right → act x i = x i
  localInputs : ∀ x y, x left = y left → x right = y right →
    act x left = act y left ∧ act x right = act y right

def near (x y : State W) (k : W) := ∀ i, i ≠ k → x i = y i
def run (gs : List (Binary W)) (x : State W) := gs.foldl (fun z g => g.act z) x

-- The observer is given even the entire terminal word.
inductive Reach : List (Binary W) → State W → State W → Prop where
  | read {x y} (k : W) (h : near x y k) : Reach [] x y
  | wait {g : Binary W} {gs x y} (h : Reach gs (g.act x) y) : Reach (g :: gs) x y
  | fault {g : Binary W} {gs x z}
      (h : ∀ i, i ≠ g.left → i ≠ g.right → g.act x i = z i) :
      Reach (g :: gs) x (run gs z)

theorem simulate (gs : List (Binary W)) (x y : State W) (k : W) (h : near x y k) :
    Reach gs x (run gs y) := by
  induction gs generalizing x y with
  | nil => exact Reach.read k h
  | cons g gs ih =>
    change Reach (g :: gs) x (run gs (g.act y))
    by_cases t : k = g.left ∨ k = g.right
    · apply Reach.fault
      intro i a b
      have ne : i ≠ k := fun e => (show i = g.left ∨ i = g.right from e.symm ▸ t).elim a b
      rw [g.frame x i a b, g.frame y i a b, h i ne]
    · apply Reach.wait
      apply ih
      have e := g.localInputs x y (h _ (fun f => t (.inl f.symm)))
        (h _ (fun f => t (.inr f.symm)))
      intro i hi
      by_cases a : i = g.left
      · exact a.symm ▸ e.1
      by_cases b : i = g.right
      · exact b.symm ▸ e.2
      rw [g.frame x i a b, g.frame y i a b, h i hi]

theorem noBinary (gs : List (Binary W)) (x y : State W) (k : W) (h : near x y k)
    (dec : State W → Option Bool) (cleanB : dec (run gs y) = some true) :
    ¬ (∀ z, Reach gs x z → dec z ≠ some true) :=
  fun safe => safe _ (simulate gs x y k h) cleanB

-- p,q,r are the terminal XOR effects of the three post-gate wires.
-- A full flip simulates the opposite clean class. No allowed subset
-- (including no fault) may produce that same shift.
def separates (p q r : Nat) :=
  (p ^^^ q ^^^ r) ∉ [0,p,q,r,p ^^^ q,p ^^^ r,q ^^^ r]

theorem live {p q r : Nat} (h : separates p q r) :
    p ≠ 0 ∧ q ≠ 0 ∧ r ≠ 0 ∧ p ^^^ q ^^^ r ≠ 0 := by
  unfold separates at h
  refine ⟨?_, ?_, ?_, ?_⟩ <;> intro e <;> apply h <;> simp [e]

theorem threeReads {p q r k : Nat} (h : separates p q r)
    (hp : p < 2^k) (hq : q < 2^k) (hr : r < 2^k) : 3 ≤ k := by
  have small : ∀ a ∈ [0,1,2,3], ∀ b ∈ [0,1,2,3], ∀ c ∈ [0,1,2,3],
      ¬ separates a b c := by unfold separates; decide +kernel
  apply Classical.byContradiction
  intro hk
  have bound : 2^k ≤ 4 := by
    have : k = 0 ∨ k = 1 ∨ k = 2 := by omega
    rcases this with e | e | e <;> rw [e] <;> decide
  apply small p _ q _ r _ h <;> simp <;> omega

-- Reverse influence accounting for the suffix from the FIRST data
-- contact. Indices are live wires before, terminal reads, number of
-- first contacts, and total target charges. An ordinary operation
-- changes only its control column. A first contact keeps all three live.
def active (a : Nat) := if a = 0 then 0 else 1
inductive Trace (k : Nat) : Nat → Nat → Nat → Prop where
  | done : Trace k k 0 0
  | ordinary {u v n cost fee} (change : u ≤ v + 1) (paid : 1 ≤ fee)
      (tail : Trace k v n cost) : Trace k u n (cost + fee)
  | first {p q r rest n cost} (sep : separates p q r)
      (tail : Trace k (rest + active p + active q + active r) n cost) :
      Trace k (rest + active (p ^^^ q ^^^ r) + active q + active r) (n+1) (cost+2)

theorem count {k u n cost : Nat} (h : Trace k u n cost) : u + 2*n ≤ k + cost := by
  induction h with
  | done => omega
  | ordinary change paid tail ih => omega
  | first sep tail ih =>
    obtain ⟨a,b,c,d⟩ := live sep
    simp [active,a,b,c,d] at ih ⊢
    omega

theorem floorPrice {k u cost prep reads p q r : Nat}
    (h : Trace k u 7 cost) (start : 9 ≤ u) (blanks : 2 ≤ prep) (prices : 2*k ≤ reads)
    (sep : separates p q r) (hp : p < 2^k) (hq : q < 2^k) (hr : r < 2^k) :
    28 ≤ prep + cost + reads := by
  have := count h
  have := threeReads sep hp hq hr
  omega

#print axioms simulate
#print axioms noBinary
#print axioms live
#print axioms threeReads
#print axioms count
#print axioms floorPrice
end Contact
