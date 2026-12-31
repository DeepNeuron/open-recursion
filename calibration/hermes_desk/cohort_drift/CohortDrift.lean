import Std

/-! Fixed binary outcomes, uniform weights. All rate statements are cleared of
denominators. Only interpret them as rates when both reports are nonempty. -/
namespace CohortDrift

/-- Number of successes in a block of distinct IDs. -/
def hits : List Bool → Int
  | [] => 0
  | x :: xs => (x.toNat : Int) + hits xs

theorem hits_bounds (xs : List Bool) : 0 ≤ hits xs ∧ hits xs ≤ xs.length := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    cases x <;> simp [hits] <;> omega

/-- Partition one arm by ID. The shared outcomes occur only once in the data.
Orient the reports from smaller to larger, breaking ties either way. -/
structure Blocks where
  shared : List Bool
  left : List Bool
  right : List Bool
  ordered : left.length ≤ right.length

def m (x : Blocks) : Int := (x.shared.length : Int) + x.left.length
def n (x : Blocks) : Int := (x.shared.length : Int) + x.right.length

def denom (x : Blocks) : Int := m x * n x

/-- Numerator of larger rate minus smaller rate over m*n. -/
def change (x : Blocks) : Int :=
  m x * (hits x.shared + hits x.right) - n x * (hits x.shared + hits x.left)

/-- Dividing by m*n gives right.length / n. -/
def radius (x : Blocks) : Int := m x * x.right.length

private theorem block_bound (c a b s u v : Int)
    (ord : a ≤ b) (hs : 0 ≤ s ∧ s ≤ c) (hu : 0 ≤ u ∧ u ≤ a)
    (hv : 0 ≤ v ∧ v ≤ b) :
    let d := (c+a)*(s+v) - (c+b)*(s+u);
    -((c+a)*b) ≤ d ∧ d ≤ (c+a)*b := by
  have h₁ := Int.mul_le_mul_of_nonneg_left hs.1 (show 0 ≤ b-a by omega)
  have h₂ := Int.mul_le_mul_of_nonneg_left hs.2 (show 0 ≤ b-a by omega)
  have h₃ := Int.mul_le_mul_of_nonneg_left hu.1 (show 0 ≤ c+b by omega)
  have h₄ := Int.mul_le_mul_of_nonneg_left hu.2 (show 0 ≤ c+b by omega)
  have h₅ := Int.mul_le_mul_of_nonneg_left hv.1 (show 0 ≤ c+a by omega)
  have h₆ := Int.mul_le_mul_of_nonneg_left hv.2 (show 0 ≤ c+a by omega)
  simp only [Int.mul_zero, Int.mul_sub, Int.sub_mul, Int.add_mul, Int.mul_add, Int.mul_comm] at *
  omega

theorem one_arm (x : Blocks) : -radius x ≤ change x ∧ change x ≤ radius x :=
  block_bound _ _ _ _ _ _ (Int.ofNat_le.mpr x.ordered)
    (hits_bounds x.shared) (hits_bounds x.left) (hits_bounds x.right)

/-- A common roster must have the same three block sizes in both arms. -/
def aligned (t c : Blocks) : Prop :=
  t.shared.length = c.shared.length ∧ t.left.length = c.left.length ∧
  t.right.length = c.right.length

theorem paired (t c : Blocks) (h : aligned t c) :
    -(2 * radius t) ≤ change t - change c ∧ change t - change c ≤ 2 * radius t := by
  have eq : radius t = radius c := by simp only [radius, m, h.1, h.2.1, h.2.2]
  have ht := one_arm t
  have hc := one_arm c
  omega

/-- For separate arm rosters, restore chronological order before subtracting. -/
def chronological (x : Blocks) (reverse : Bool) : Int :=
  if reverse then -change x else change x

theorem separate (t c : Blocks) (rt rc : Bool) :
    let d := chronological t rt * denom c - chronological c rc * denom t
    let r := radius t * denom c + radius c * denom t;
    -r ≤ d ∧ d ≤ r := by
  have scale (x y : Blocks) (rev : Bool) :
      -(radius x * denom y) ≤ chronological x rev * denom y ∧
      chronological x rev * denom y ≤ radius x * denom y := by
    have pos : 0 ≤ denom y := by
      unfold denom m n
      apply Int.mul_nonneg <;> omega
    have lo := Int.mul_le_mul_of_nonneg_right (one_arm x).1 pos
    have hi := Int.mul_le_mul_of_nonneg_right (one_arm x).2 pos
    rw [Int.neg_mul] at lo
    cases rev <;> simp only [chronological, if_true, Bool.false_eq_true,
      if_false, Int.neg_mul] <;> omega
  have ht := scale t c rt
  have hc := scale c t rc
  omega

/-- r shared IDs, k replacements and e extra IDs in the larger report. -/
def exampleArm (r k e : Nat) (up : Bool) : Blocks where
  shared := List.replicate r (!up)
  left := List.replicate k (!up)
  right := List.replicate (k + e) up
  ordered := by simp

private theorem constant_hits (j : Nat) (b : Bool) :
    hits (List.replicate j b) = if b then (j : Int) else 0 := by
  induction j with
  | zero => simp [hits]
  | succ j ih =>
    rw [List.replicate_succ, hits, ih]
    cases b <;> simp <;> omega

theorem attained (r k e : Nat) (up : Bool) :
    change (exampleArm r k e up) =
      if up then radius (exampleArm r k e up) else -radius (exampleArm r k e up) := by
  cases up <;> simp [exampleArm, change, m, n, radius, constant_hits,
    Int.add_mul, Int.mul_add, Int.mul_comm] <;> omega

/-- A witness for every overlap, swap count, size gap and sign.
The common denominator is (r+k)*(r+k+e), so the sharp rate bound is
2*(k+e)/(r+k+e) for r+k > 0. At e = 0 this is 2*k/(r+k). -/
theorem sharp (r k e : Nat) (up : Bool) :
    let t := exampleArm r k e up
    let c := exampleArm r k e (!up)
    let peak := 2 * ((r : Int) + k) * ((k : Int) + e)
    aligned t c ∧ denom t = ((r : Int) + k) * ((r : Int) + (k + e : Nat)) ∧
      change t - change c = if up then peak else -peak := by
  dsimp only
  rw [attained, attained, Int.mul_assoc]
  cases up <;> simp [aligned, denom, m, n, radius, exampleArm] <;> omega

/-- Independently orient either arm so its chronological difference
takes the desired sign, even when one cohort shrinks and the other grows. -/
theorem oriented (r k e : Nat) (rev up : Bool) :
    let x := exampleArm r k e (if rev then !up else up)
    chronological x rev = if up then radius x else -radius x := by
  dsimp only [chronological]
  rw [attained]
  cases rev <;> cases up <;> simp

/-- The sum of the two per-arm bounds is itself attainable, including
when the two reports change size in opposite directions. -/
theorem separate_sharp (r₁ k₁ e₁ r₂ k₂ e₂ : Nat) (rt rc up : Bool) :
    let t := exampleArm r₁ k₁ e₁ (if rt then !up else up)
    let c := exampleArm r₂ k₂ e₂ (if rc then !(!up) else !up)
    let peak := radius t * denom c + radius c * denom t
    chronological t rt * denom c - chronological c rc * denom t =
      if up then peak else -peak := by
  dsimp only
  rw [oriented, oriented]
  cases up <;> simp only [Bool.not_true, Bool.not_false, Bool.false_eq_true,
    if_true, if_false, Int.neg_mul] <;> omega

end CohortDrift
