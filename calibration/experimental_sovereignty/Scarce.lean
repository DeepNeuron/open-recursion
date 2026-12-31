import Adaptive
namespace Sovereignty

/-- Race two counters. A zero positive threshold accepts the current
state. A zero negative threshold permits the next delivery. -/
def survey (retry : Plan) : Nat → Nat → Plan
  | 0, _ => .stop
  | _+1, 0 => retry
  | y+1, n+1 => .read (survey retry y (n+1)) (survey retry (y+1) n)
termination_by y n => y+n

def limited (r : Nat) : Nat → Plan
  | 0 => .issue .stop
  | d+1 => .issue (survey (limited r d) (r+1) (r+1))

/-- Impossible answer histories should not inflate the depth of a policy.
Cut them off at the claimed budget and prove this preserves safety. -/
def trim : Nat → Plan → Plan
  | 0, _ => .stop
  | _+1, .stop => .stop
  | k+1, .issue p => .issue (trim k p)
  | k+1, .read y n => .read (trim k y) (trim k n)

theorem trim_bounds (k : Nat) (p : Plan) :
    depth (trim k p) ≤ k ∧ writes (trim k p) ≤ writes p := by
  induction p generalizing k with
  | stop => cases k <;> simp [trim,depth,writes]
  | issue p ih =>
    cases k with
    | zero => simp [trim,depth,writes]
    | succ k =>
      have := ih k
      simp only [trim,depth,writes]
      omega
  | read y n iy ino =>
    cases k with
    | zero => simp [trim,depth,writes]
    | succ k =>
      have := iy k
      have := ino k
      simp only [trim,depth,writes]
      omega

theorem survey_writes (p : Plan) (y n : Nat) : writes (survey p y n) ≤ writes p := by
  cases y with
  | zero => simp [survey,writes]
  | succ y =>
    cases n with
    | zero => simp [survey]
    | succ n =>
      rw [survey,writes]
      exact Nat.max_le.mpr ⟨survey_writes p y (n+1), survey_writes p (y+1) n⟩
termination_by y+n

theorem limited_writes (d r : Nat) : writes (limited r d) ≤ d+1 := by
  induction d with
  | zero => simp [limited,writes]
  | succ d ih =>
    rw [limited,writes]
    have := survey_writes (limited r d) (r+1) (r+1)
    omega

/-- A correct delivery can only lose the race if n false negatives are
still affordable. Every read costs one unit of fuel. -/
theorem positive_race (p : Plan) (y n k d g : Nat) (lies : g < n)
    (fuel : y+g ≤ k) : safe (trim k (survey p y n)) true d g := by
  cases y with
  | zero => cases k <;> simp [survey,trim,safe]
  | succ y =>
    cases n with
    | zero => omega
    | succ n =>
      cases k with
      | zero => omega
      | succ k =>
        rw [survey,trim,safe]
        exact ⟨positive_race p y (n+1) k d g lies (by omega),
          fun e => positive_race p (y+1) n k d _ (by omega) (by omega)⟩
termination_by k

/-- A failed delivery needs n genuine negatives plus the false positives
it actually encounters. Each false positive consumes a future lie. -/
theorem negative_race (p : Plan) (y n k d g b : Nat) (lies : g < y)
    (fuel : n+g+b ≤ k)
    (retry : ∀ j t, j ≤ g → j+b ≤ t → safe (trim t p) false d j) :
    safe (trim k (survey p y n)) false d g := by
  cases y with
  | zero => omega
  | succ y =>
    cases n with
    | zero =>
      rw [survey]
      exact retry g k (by omega) (by omega)
    | succ n =>
      cases k with
      | zero => omega
      | succ k =>
        rw [survey,trim,safe]
        exact ⟨negative_race p (y+1) n k d g b lies (by omega) retry,
          fun e => negative_race p y (n+1) k d _ b (by omega) (by omega)
            (fun j t hj ht => retry j t (by omega) ht)⟩
termination_by k

theorem limited_ok (d r g k : Nat) (lies : g ≤ r)
    (fuel : d*(r+2)+g+1 ≤ k) : safe (trim k (limited r d)) false d g := by
  induction d generalizing g k with
  | zero =>
    cases k with
    | zero => omega
    | succ k => cases k <;> simp [limited,trim,safe]
  | succ d ih =>
    rw [Nat.succ_mul] at fuel
    cases k with
    | zero => omega
    | succ k =>
      rw [limited,trim,safe]
      refine ⟨positive_race _ _ _ _ _ _ (by omega) (by omega),?_⟩
      intro _
      apply negative_race _ _ _ _ _ _ (d*(r+2)+1) (by omega) (by omega)
      intro j t hj ht
      exact ih j t (by omega) (by omega)

def scarce (d r : Nat) := trim (scarceCost d r) (limited r d)

theorem scarce_optimum (d r : Nat) :
    solves (scarce d r) d r ∧ writes (scarce d r) = d+1 ∧
    depth (scarce d r) = scarceCost d r ∧
    ∀ p, solves p d r → writes p ≤ d+1 → scarceCost d r ≤ depth p := by
  have ok : solves (scarce d r) d r := by
    cases d with
    | zero => simp [scarce,scarceCost,limited,trim,solves,safe]
    | succ d =>
      apply limited_ok
      · omega
      · simp [scarceCost]
  have h := trim_bounds (scarceCost d r) (limited r d)
  have cap : writes (scarce d r) ≤ d+1 := Nat.le_trans h.2 (limited_writes d r)
  exact ⟨ok,Nat.le_antisymm cap (writes_needed _ _ _ ok),
    Nat.le_antisymm h.1 (scarce_lower _ _ _ ok cap),fun p => scarce_lower p d r⟩

end Sovereignty
#print axioms Sovereignty.writes_needed
#print axioms Sovereignty.scarce_optimum
