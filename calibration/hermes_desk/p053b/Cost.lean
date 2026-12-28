import Init

namespace Cost

def loss (damage price : Nat) (swap : Bool) := if swap then price else damage
def optimal (d c : Nat) (a : Bool) := loss d c a = min d c
def regret (d c : Nat) (a : Bool) := loss d c a - min d c

theorem repair_iff (d c : Nat) : optimal d c true ↔ c ≤ d := by
  simp [optimal, loss, Nat.min_def]
  split <;> omega

theorem keep_iff (d c : Nat) : optimal d c false ↔ d ≤ c := by
  simp [optimal, loss, Nat.min_def]
  split <;> omega

theorem tie (d : Nat) (a : Bool) : optimal d d a := by
  cases a <;> simp [optimal, loss]

theorem rising_price (d low high : Nat) (h : low < high)
    (kept : optimal d low false) : ¬optimal d high true := by
  rw [keep_iff] at kept
  rw [repair_iff]
  omega

theorem missed_savings (d c : Nat) (h : c < d) : regret d c false = d-c := by
  simp [regret, loss, Nat.min_eq_right (Nat.le_of_lt h)]

-- Symmetric probes make any fixed choice pay exactly one margin.
theorem constant_penalty (d m : Nat) (h : m ≤ d) (a : Bool) :
    regret d (d-m) a + regret d (d+m) a = m := by
  cases a <;> simp [regret, loss, Nat.min_eq_right (Nat.sub_le d m),
    Nat.min_eq_left (Nat.le_add_right d m)] <;> omega

theorem price_alone_fails (a : Bool) : ¬(optimal 4 6 a ∧ optimal 8 6 a) := by
  cases a <;> unfold optimal <;> decide

def bits (s : String) := s.toList.map (· == '1')
def atArm (w : List Bool) (side i j : Nat) := w[2+72*side+4*i+j]!
def copyOK (w : List Bool) := !w[0]! && w[1]!
def ints (xs : List Bool) := xs.map Bool.toNat
def plus (a b : List Nat) := List.zipWith (· + ·) a b
def damage (i : Nat) := 4 * (i/6)
def price (i : Nat) := 2 * (i%6)

def cell (w : List Bool) (i : Nat) : List Nat :=
  let shot := fun s =>
    let get := atArm w s i
    let cost := fun j => loss (damage i) (price i) (get j)
    ints ((List.range 4).map get ++ [get 0 && !get 2, !get 0 && get 2,
      decide (cost 2 < cost 1), decide (cost 1 < cost 2),
      decide (cost 3 < cost 1), decide (cost 1 < cost 3)])
  let counts := plus (shot 0) (shot 1)
  let flips := (List.range 4).map fun j => atArm w 0 i j != atArm w 1 i j
  counts.take 4 ++ ints flips ++ counts.drop 4

def probes : List (Nat × Nat) := [(7,9),(15,17),(15,9)]
def pair (w : List Bool) (s : Nat) (ij : Nat × Nat) : List Bool :=
  let lo := atArm w s ij.1
  let hi := atArm w s ij.2
  let pass := fun j => lo j && !hi j
  let miss := pass 0 && !lo 2
  (List.range 4).map pass ++ [miss, pass 0 && hi 2, pass 0 && pass 2,
    miss && copyOK w, miss && lo 3, miss && !lo 3]

def curve (w : List Bool) (s k : Nat) : List Bool :=
  let a := fun j i => atArm w s (6*k+i) j
  let same := fun j => (List.range 6).all fun i => a j i == a j 0
  let rises := fun j => (List.range 5).any fun i => !(a j i) && a j (i+1)
  let right := fun j => (List.range 6).all fun i =>
    loss (4*k) (2*i) (a j i) == min (4*k) (2*i)
  let js := List.range 4
  js.map same ++ js.map rises ++ js.map right

def role (s : String) : List Nat :=
  let w := bits s
  let test := fun k j => (pair w 0 probes[k]!)[j]! || (pair w 1 probes[k]!)[j]!
  let robust := fun k => (pair w 0 probes[k]!)[4]! && (pair w 1 probes[k]!)[4]!
  let gap := test 0 4 || test 1 4
  let perfect := (List.range 4).map fun j => (List.range 2).all fun side =>
    (List.range 3).all fun k => (curve w side k)[8+j]!
  let flags := [copyOK w, test 0 0 || test 1 0, gap, gap && copyOK w,
    robust 0 || robust 1, test 0 4 && test 1 4] ++ perfect
  let paired := probes.map fun ij => plus (ints (pair w 0 ij)) (ints (pair w 1 ij))
  let both := probes.map fun ij =>
    ints ((List.zipWith (· && ·) (pair w 0 ij) (pair w 1 ij)).take 5)
  let curves := (List.range 3).map fun k => plus (ints (curve w 0 k)) (ints (curve w 1 k))
  ints flags ++ ((List.range 18).map (cell w)).flatten ++ paired.flatten ++
    both.flatten ++ curves.flatten

def audit (s : String) :=
  (s.splitOn " ").foldl (fun acc word => plus acc (role word)) (List.replicate 343 0)

end Cost
