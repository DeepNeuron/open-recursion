import Std

/- Affinity IV. Values are integer scores on a fixed panel. X denotes
   one exposure history, and C its specified counterfactual alternative.
   The terminal comparison always uses the same inputs in both worlds. -/
namespace AffinityIV

structure Branch where
  early : Int
  late : Int
  offset : Int

def score (p : Branch) := (p.early - p.offset, p.late - p.offset)
def effect (x c : Branch) := (x.early - c.early, x.late - c.late)
def change (p : Int × Int) := p.2 - p.1

-- Unknown channel offsets need not be identified separately.
theorem relative_calibration (x c : Branch) :
    let gap := x.offset - c.offset
    effect x c = ((score x).1 - (score c).1 + gap,
                  (score x).2 - (score c).2 + gap) := by
  simp only [effect,score,Prod.mk.injEq]
  omega

theorem cancellation (x c : Branch) :
    change (effect x c) = change (score x) - change (score c) := by
  unfold change score effect
  dsimp
  omega

-- Given both observed trajectories, the gap and the absolute level
-- of the causal effect contain precisely the same missing information.
theorem missing_information (x c y d : Branch)
    (hx : score x = score y) (hc : score c = score d) :
    effect x c = effect y d ↔ x.offset - c.offset = y.offset - d.offset := by
  simp only [score,effect,Prod.mk.injEq] at *
  omega

-- Even a perfectly known exposed policy and a common pre-score can
-- coexist with opposite causal effects at the same later time.
theorem missing_branch :
    let x : Branch := ⟨2,2,0⟩
    let a : Branch := ⟨2,1,0⟩
    let b : Branch := ⟨2,3,0⟩
    a.early = b.early ∧ (effect x a).2 = 1 ∧ (effect x b).2 = -1 := by
  decide +kernel

-- At both observed times, either sign can be possible while the
-- effect unambiguously grows by two units.
theorem sign_twins :
    let x : Branch := ⟨0,2,-1⟩
    let c : Branch := ⟨3,3,1⟩
    let y : Branch := ⟨2,4,1⟩
    let d : Branch := ⟨1,1,-1⟩
    score x = score y ∧ score c = score d ∧
    effect x c = (-3,-1) ∧ effect y d = (1,3) ∧
    change (effect x c) = 2 ∧ change (effect y d) = 2 := by
  decide +kernel

-- Let dx and dc be changes in the measurement offsets. Bound the
-- change in effect with a budget on drift in EACH branch.
theorem drift (trueChange reported dx dc rx rc : Int)
    (model : reported = trueChange - dx + dc)
    (hx : -rx ≤ dx ∧ dx ≤ rx) (hc : -rc ≤ dc ∧ dc ≤ rc) :
    reported - rx - rc ≤ trueChange ∧ trueChange ≤ reported + rx + rc := by
  omega

-- Matching the two offset drifts is enough. Neither need vanish.
theorem common_drift (trueChange reported dx dc : Int)
    (model : reported = trueChange - dx + dc) :
    trueChange = reported ↔ dx = dc := by omega

/- General inverse problem. An edge i → j with cost k means z j - z i ≤ k.
   A checked distance certificate consists of one path per ordered pair,
   zero diagonal, and rows that respect every original edge. No finite
   enumeration or assumption of independent uncertainty intervals here. -/
variable {V : Type}
abbrev Graph (V : Type) := V → V → Int → Prop
def Fits (g : Graph V) (z : V → Int) :=
  ∀ i j k, g i j k → z j - z i ≤ k

inductive Walk (g : Graph V) : V → V → Int → Prop where
  | stay (a) : Walk g a a 0
  | extend {i j k : V} {a b : Int} : Walk g i j a → g j k b → Walk g i k (a+b)

theorem path_bound {g : Graph V} {z : V → Int} (ok : Fits g z)
    {i j : V} {k : Int} (p : Walk g i j k) : z j - z i ≤ k := by
  induction p with
  | stay => omega
  | extend _ edge ih => have := ok _ _ _ edge; omega

theorem inconsistent {g : Graph V} {i : V} {k : Int} (p : Walk g i i k)
    (negative : k < 0) : ¬ ∃ z, Fits g z := by
  rintro ⟨z,h⟩
  have := path_bound h p
  omega

structure Cert (g : Graph V) where
  dist : V → V → Int
  zero : ∀ i, dist i i = 0
  path : ∀ i j, Walk g i j (dist i j)
  row : ∀ i, Fits g (dist i)

variable {g : Graph V}

theorem level (p : Cert g) (a b : V) :
    (∀ z, Fits g z → -p.dist b a ≤ z b - z a ∧ z b - z a ≤ p.dist a b) ∧
    (∃ z, Fits g z ∧ z b - z a = -p.dist b a) ∧
    (∃ z, Fits g z ∧ z b - z a = p.dist a b) := by
  refine ⟨?_, ⟨p.dist b,p.row b,?_⟩, ⟨p.dist a,p.row a,?_⟩⟩
  · intro z ok
    have := path_bound ok (p.path a b)
    have := path_bound ok (p.path b a)
    omega
  · rw [p.zero]; omega
  · rw [p.zero]; omega

-- A common origin can always be set to zero without losing a witness.
theorem normalize {z : V → Int} (ok : Fits g z) (o : V) :
    let u := fun i => z i - z o
    Fits g u ∧ u o = 0 ∧ ∀ i j, u j - u i = z j - z i := by
  dsimp
  refine ⟨?_,by omega,fun i j => by omega⟩
  intro i j k e
  have := ok i j k e
  dsimp
  omega

def delta (z : V → Int) (a b c d : V) := z b - z a + (z d - z c)

def ceiling (p : Cert g) (a b c d : V) :=
  min (p.dist a b + p.dist c d) (p.dist a d + p.dist c b)

private theorem attain (p : Cert g) (a b c d : V)
    (h : p.dist a b + p.dist c d ≤ p.dist a d + p.dist c b) :
    ∃ z, Fits g z ∧ delta z a b c d = p.dist a b + p.dist c d := by
  let t := p.dist a b - p.dist c b
  let z := fun i => min (p.dist a i) (p.dist c i + t)
  refine ⟨z,?_,?_⟩
  · intro i j k e
    have h1 := p.row a i j k e
    have h2 := p.row c i j k e
    dsimp [z]
    omega
  · have h1 := path_bound (p.row c) (p.path a b)
    have h2 := path_bound (p.row a) (p.path c b)
    dsimp [delta,z,t]
    rw [p.zero,p.zero]
    omega

-- The cross-pairing can improve on subtracting two marginal intervals.
theorem sharp_upper (p : Cert g) (a b c d : V) :
    (∀ z, Fits g z → delta z a b c d ≤ ceiling p a b c d) ∧
    ∃ z, Fits g z ∧ delta z a b c d = ceiling p a b c d := by
  constructor
  · intro z ok
    have h1 := path_bound ok (p.path a b)
    have h2 := path_bound ok (p.path c d)
    have h3 := path_bound ok (p.path a d)
    have h4 := path_bound ok (p.path c b)
    unfold delta ceiling
    omega
  · rcases Int.le_total (p.dist a b + p.dist c d) (p.dist a d + p.dist c b) with h|h
    · have he : ceiling p a b c d = p.dist a b + p.dist c d := by unfold ceiling; omega
      rw [he]
      exact attain p a b c d h
    · obtain ⟨z,ok,e⟩ := attain p a d c b h
      refine ⟨z,ok,?_⟩
      unfold delta ceiling at *
      omega

theorem sharp_lower (p : Cert g) (a b c d : V) :
    (∀ z, Fits g z → -ceiling p b a d c ≤ delta z a b c d) ∧
    ∃ z, Fits g z ∧ delta z a b c d = -ceiling p b a d c := by
  obtain ⟨bound,z,ok,e⟩ := sharp_upper p b a d c
  refine ⟨?_,z,ok,?_⟩
  · intro u hu
    have := bound u hu
    unfold delta at *
    omega
  · unfold delta at *
    omega

theorem identified (p : Cert g) (a b c d : V) :
    (∀ x y, Fits g x → Fits g y → delta x a b c d = delta y a b c d) ↔
    ceiling p a b c d = -ceiling p b a d c := by
  obtain ⟨up,u,hu,eu⟩ := sharp_upper p a b c d
  obtain ⟨lo,v,hv,ev⟩ := sharp_lower p a b c d
  constructor
  · intro h
    rw [← eu,← ev,h u v hu hv]
  · intro eq x y hx hy
    have ux := up x hx
    have uy := up y hy
    have lx := lo x hx
    have ly := lo y hy
    omega

#print axioms relative_calibration
#print axioms cancellation
#print axioms missing_information
#print axioms missing_branch
#print axioms sign_twins
#print axioms drift
#print axioms common_drift
#print axioms path_bound
#print axioms inconsistent
#print axioms level
#print axioms normalize
#print axioms sharp_upper
#print axioms sharp_lower
#print axioms identified
end AffinityIV

namespace AffinityIV
/- Recovering a policy from its consequences needs a calibrated response
   model. Use common-denominator integer units. A score is an exact mean
   on that scale, not a single stochastic draw. -/

def channel (base gain policy : Int) := base + gain * policy

theorem invertible (base gain p q : Int) (sensitive : gain ≠ 0) :
    channel base gain p = channel base gain q ↔ p = q := by
  unfold channel
  constructor
  · intro h
    exact Int.eq_of_mul_eq_mul_left sensitive (Int.add_left_cancel h)
  · intro h; rw [h]

theorem blind (base p q : Int) : channel base 0 p = channel base 0 q := by
  simp [channel]

theorem separate (a b g h p q : Int) :
    channel b h q - channel a g p =
      h * (q-p) + (b-a) + (h-g) * p := by
  unfold channel
  rw [Int.mul_sub,Int.sub_mul]
  omega

-- The same policy can improve its score. The same score can mask a change.
theorem masking :
    channel 0 1 2 < channel 1 1 2 ∧
    channel 0 1 2 = channel (-1) 1 3 := by decide +kernel

-- On a panel with n items, a and b are the numbers verified in the
-- exposed and control branches. z is the number verified in both.
def joint (n a b z : Int) := 0 ≤ z ∧ z ≤ a ∧ z ≤ b ∧ 0 ≤ n-a-b+z

theorem switches (n a b : Int) (ha : 0 ≤ a ∧ a ≤ n) (hb : 0 ≤ b ∧ b ≤ n) :
    let lo := max (a-b) (b-a)
    let hi := min (a+b) (2*n-a-b)
    (∀ z, joint n a b z → lo ≤ a+b-2*z ∧ a+b-2*z ≤ hi) ∧
    (∃ z, joint n a b z ∧ a+b-2*z = lo) ∧
    (∃ z, joint n a b z ∧ a+b-2*z = hi) := by
  dsimp
  refine ⟨?_, ⟨min a b,?_⟩, ⟨max 0 (a+b-n),?_⟩⟩
  · intro z h
    unfold joint at h
    omega
  · unfold joint
    omega
  · unfold joint
    omega

#print axioms invertible
#print axioms blind
#print axioms separate
#print axioms masking
#print axioms switches
end AffinityIV
