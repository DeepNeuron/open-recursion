namespace Memory
set_option maxHeartbeats 5000000

/-- For each sign of the score we store both bounds without absolute values.
    m and b are the mean and alignment scaled by n. -/
def safe (n m b u v : Int) : Prop :=
  -n ≤ m ∧ m ≤ n ∧ -u ≤ b ∧ b ≤ u ∧
  b+m ≤ v ∧ b-m ≤ v ∧ -b+m ≤ v ∧ -b-m ≤ v

def bit (x : Int) : Prop := x = -1 ∨ x = 1

/-- a,c,d,e are the truth table in --,-+,+-,++ order.
    The new moments have denominator 4n. -/
theorem transition (n m b u v a c d e : Int)
    (h : safe n m b u v) (hu : 0 ≤ u) (hv : n ≤ v) (hstep : 2*u ≤ n+v) (hpair : 2*v ≤ 2*n+u)
    (ha : bit a) (hc : bit c) (hd : bit d) (he : bit e) :
    safe (4*n)
      ((a+c)*(n-m)+(d+e)*(n+m))
      ((d+e-a-c)*b+(c-a)*(n-m)+(e-d)*(n+m))
      (2*(v+n)) (4*n+2*u) := by
  unfold safe at *
  rcases ha with rfl | rfl <;> rcases hc with rfl | rfl <;>
    rcases hd with rfl | rfl <;> rcases he with rfl | rfl <;>
    simp only [Int.reduceNeg, Int.reduceAdd, Int.reduceSub, Int.zero_mul, Int.add_zero,
      Int.zero_add, Int.mul_add, Int.mul_sub, Int.neg_mul] <;> omega

def envelope : Nat → Nat × Nat × Nat
  | 0 => (1,0,1)
  | t+1 =>
    let (n,u,v) := envelope t
    (4*n, 2*(v+n), 4*n+2*u)

theorem invariant (t : Nat) :
    let (n,u,v) := envelope t
    n ≤ v ∧ 2*u ≤ n+v ∧ 2*v ≤ 2*n+u ∧ 3*u < 4*n ∧ 3*v < 5*n := by
  induction t with
  | zero => decide
  | succ t ih =>
    simp only [envelope]
    generalize envelope t = e at *
    rcases e with ⟨n,u,v⟩
    simp only at ih ⊢
    omega

theorem nine :
    let (n,u,_) := envelope 9
    256*u = 341*n := by decide +kernel

-- At a fixed receiver the nine initial cells emerge in reverse order.
def tick (s : Nat → Int) : Nat → Int
  | 0 => s 0
  | i+1 => s i

def run (s : Nat → Int) : Nat → Nat → Int
  | 0 => s
  | t+1 => tick (run s t)

theorem history (s : Nat → Int) (t i : Nat) : run s t i = s (i-t) := by
  induction t generalizing i with
  | zero => rfl
  | succ t ih =>
    cases i with
    | zero => simp only [run, tick, ih, Nat.zero_sub]
    | succ i => simp only [run, tick, ih, Nat.succ_sub_succ_eq_sub]

theorem sumHistory (s : Nat → Int) :
    ((List.range 9).map fun t => run s t 8).sum = ((List.range 9).map s).sum := by
  simp only [List.range_succ, List.range_zero, List.map_append, List.map_nil,
    List.map_cons, List.sum_nil, List.sum_cons, history]
  simp <;> omega

end Memory
#print axioms Memory.transition
#print axioms Memory.invariant
#print axioms Memory.nine
#print axioms Memory.history
#print axioms Memory.sumHistory
