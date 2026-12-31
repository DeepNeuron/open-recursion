import Std

/- Affinity VI. Tables are in order 00, 01, 10, 11.
   Counts use integers with explicit nonnegativity hypotheses. -/
namespace AffinityVI

structure Table where
  t00 : Int
  t01 : Int
  t10 : Int
  t11 : Int
  deriving DecidableEq, Repr

def cells (n a b x : Int) : Table := ⟨n-a-b+x, b-x, a-x, x⟩
def lower (n a b : Int) := max 0 (a+b-n)
def upper (a b : Int) := min a b

def Panel (n a b : Int) (p : Table) : Prop :=
  0 ≤ p.t00 ∧ 0 ≤ p.t01 ∧ 0 ≤ p.t10 ∧ 0 ≤ p.t11 ∧
  p.t00 + p.t01 + p.t10 + p.t11 = n ∧ p.t10 + p.t11 = a ∧ p.t01 + p.t11 = b

theorem panel_iff (p : Table) (n a b : Int) :
    Panel n a b p ↔ p = cells n a b p.t11 ∧ lower n a b ≤ p.t11 ∧ p.t11 ≤ upper a b := by
  cases p
  simp [Panel, cells, lower, upper, Table.mk.injEq]
  omega

theorem realize (n a b x : Int) :
    Panel n a b (cells n a b x) ↔ lower n a b ≤ x ∧ x ≤ upper a b := by
  rw [panel_iff]
  simp [cells]

def dot (t p : Table) : Int :=
  t.t00*p.t00 + t.t01*p.t01 + t.t10*p.t10 + t.t11*p.t11

def mixed (t : Table) := t.t00 - t.t01 - t.t10 + t.t11

def offset (t : Table) (n a b : Int) :=
  t.t00*n + (t.t10-t.t00)*a + (t.t01-t.t00)*b

theorem affine (t : Table) (n a b x : Int) :
    dot t (cells n a b x) = offset t n a b + mixed t * x := by
  simp only [dot, cells, mixed, offset, Int.mul_add, Int.mul_sub, Int.add_mul, Int.sub_mul]
  omega

theorem same_reading (t : Table) (n a b x y : Int) :
    dot t (cells n a b x) = dot t (cells n a b y) ↔ mixed t = 0 ∨ x = y := by
  rw [affine, affine]
  constructor
  · intro h
    have he : mixed t * (x-y) = 0 := by rw [Int.mul_sub]; omega
    have ho := Int.mul_eq_zero.mp he
    omega
  · rintro (h | h) <;> simp [h]

-- A probe is exposed to the observer as a total. This includes F.
def Determines (n a b : Int) (probes : List Table) (goal : Table) : Prop :=
  ∀ p q, Panel n a b p → Panel n a b q →
    (∀ t ∈ probes, dot t p = dot t q) → dot goal p = dot goal q

-- Universal over all panels with these margins. If every probe has zero
-- mixed difference the two endpoint panels agree on all measured totals.
theorem criterion (n a b : Int) (probes : List Table) (goal : Table)
    (feasible : lower n a b ≤ upper a b) :
    Determines n a b probes goal ↔
      lower n a b = upper a b ∨ mixed goal = 0 ∨ ∃ t ∈ probes, mixed t ≠ 0 := by
  constructor
  · intro d
    by_cases witness : ∃ t ∈ probes, mixed t ≠ 0
    · exact Or.inr (Or.inr witness)
    have h := d _ _ ((realize n a b _).mpr ⟨Int.le_refl _,feasible⟩)
      ((realize n a b _).mpr ⟨feasible,Int.le_refl _⟩) (by
        intro t ht
        apply (same_reading _ _ _ _ _ _).mpr
        exact Or.inl (Classical.byContradiction fun hn => witness ⟨t,ht,hn⟩))
    exact ((same_reading _ _ _ _ _ _).mp h).elim (fun e => .inr (.inl e)) Or.inl
  · intro condition p q hp hq eq
    obtain ⟨ep,lp,up⟩ := (panel_iff _ _ _ _).mp hp
    obtain ⟨eq',lq,uq⟩ := (panel_iff _ _ _ _).mp hq
    rw [ep,eq',same_reading]
    rcases condition with h | h | ⟨t,ht,hn⟩
    · omega
    · exact Or.inl h
    · have e := eq t ht
      rw [ep,eq',same_reading] at e
      exact Or.inr (e.resolve_left hn)

-- Pointwise version for the actual feasible readout, not just global recovery.
theorem local_criterion (n a b : Int) (probes : List Table) (goal p : Table)
    (hp : Panel n a b p) :
    (∀ q, Panel n a b q → (∀ t ∈ probes, dot t p = dot t q) → dot goal p = dot goal q) ↔
      lower n a b = upper a b ∨ mixed goal = 0 ∨ ∃ t ∈ probes, mixed t ≠ 0 := by
  obtain ⟨ep,lp,up⟩ := (panel_iff _ _ _ _).mp hp
  rw [← criterion _ _ _ _ _ (Int.le_trans lp up)]
  constructor
  · intro h u v hu hv agree
    by_cases ex : ∃ t ∈ probes, mixed t ≠ 0
    · exact (criterion n a b probes goal (Int.le_trans lp up)).mpr
        (.inr (.inr ex)) u v hu hv agree
    have all : ∀ t ∈ probes, dot t p = dot t u := by
      intro t ht
      rw [ep, ((panel_iff _ _ _ _).mp hu).1, same_reading]
      exact Or.inl (Classical.byContradiction fun hn => ex ⟨t,ht,hn⟩)
    exact (h u hu all).symm.trans (h v hv (fun t ht => (all t ht).trans (agree t ht)))
  · exact fun d q hq => d p q hp hq

def joint : Table := ⟨0,0,0,1⟩
def readA : Table := ⟨0,0,1,1⟩
def readB : Table := ⟨0,1,0,1⟩

def gains (c f : Table) : Table :=
  ⟨(1-c.t00)*f.t00, (1-c.t01)*f.t01, (1-c.t10)*f.t10, (1-c.t11)*f.t11⟩

theorem joint_suffices (n a b : Int) (f t : Table) (h : lower n a b ≤ upper a b) :
    Determines n a b [f, joint] t := by
  apply (criterion _ _ _ _ _ h).mpr
  exact .inr (.inr ⟨joint, by simp, by decide⟩)

theorem equal_rates_hidden_gains :
    Determines 6 3 3 [readB] readA ∧ ¬ Determines 6 3 3 [readB] (gains readA readB) := by
  rw [criterion _ _ _ _ _ (by decide), criterion _ _ _ _ _ (by decide)]
  simp [lower,upper,readA,readB,mixed,gains]

theorem full_reversal :
    let p := cells 6 3 3 3
    let q := cells 6 3 3 0
    dot readA p = 3 ∧ dot readA q = 3 ∧ dot readB p = 3 ∧ dot readB q = 3 ∧
    dot (gains readA readB) p = 0 ∧ dot (gains readA readB) q = 3 ∧
    dot (gains readB readA) p = 0 ∧ dot (gains readB readA) q = 3 := by decide

-- A structural sensitivity check. A table predicts one pair per aligned
-- case. One arbitrary pair replacement in any nonempty panel prevents
-- a unique control total, even given all exposed choices case by case.
abbrev Choice := Bool × Bool

def control : List Choice → Nat
  | [] => 0
  | h :: t => h.1.toNat + control t

def exposed (rows : List Choice) := rows.map Prod.snd

def Allowed (ref actual : List Choice) : Prop :=
  ∃ l r : List Choice, ∃ old new : Choice, ref = l ++ old :: r ∧ actual = l ++ new :: r

theorem control_append (l r : List Choice) :
    control (l ++ r) = control l + control r := by
  induction l with
  | nil => simp [control]
  | cons x l ih => simp [control, ih, Nat.add_assoc]

theorem exceptional_twin (ref actual : List Choice) (h : Allowed ref actual) :
    ∃ other, Allowed ref other ∧ exposed actual = exposed other ∧
      control actual ≠ control other := by
  obtain ⟨l,r,old,⟨c,f⟩,e,rfl⟩ := h
  refine ⟨l ++ (!c,f) :: r, ⟨l,r,old,(!c,f),e,rfl⟩, ?_, ?_⟩
  · simp [exposed]
  · cases c <;> simp [control_append,control] <;> omega

theorem one_bound (ref actual : List Choice) (h : Allowed ref actual) :
    control actual ≤ control ref + 1 ∧ control ref ≤ control actual + 1 := by
  obtain ⟨l,r,⟨c,f⟩,⟨d,g⟩,rfl,rfl⟩ := h
  cases c <;> cases d <;> simp [control_append,control] <;> omega

theorem direction_survives (ref actual : List Choice) (h : Allowed ref actual)
    (e : Nat) (margin : control ref + 1 < e) : control actual < e :=
  Nat.lt_of_le_of_lt (one_bound _ _ h).1 margin

-- A proposed calibration code licenses a deterministic table on a
-- specified class exactly when equal codes agree on the requested claim.
-- Quantification must include the target, not just familiar references.
theorem transferable_iff {Case Code : Type} (code : Case → Code) (claim : Case → Bool) :
    (∃ table : Code → Bool, ∀ i, table (code i) = claim i) ↔
      ∀ i j, code i = code j → claim i = claim j := by
  classical
  constructor
  · rintro ⟨t,h⟩ i j e
    rw [← h i, ← h j, e]
  · intro h
    refine ⟨fun s => if e : ∃ i, code i = s then claim e.choose else false, ?_⟩
    intro i
    have e : ∃ j, code j = code i := ⟨i,rfl⟩
    simp only [dif_pos e]
    exact h _ _ e.choose_spec

-- An arbitrarily large reference panel can agree on every calibration
-- code yet fail to fix the response of a new member in a larger class.
theorem target_outside_panel (n : Nat) :
    ∃ f g : Nat → Bool, (∀ i, i < n → f i = g i) ∧ f n ≠ g n := by
  refine ⟨fun _ => false, fun i => decide (i = n), ?_, by simp⟩
  intro i hi
  simp [Nat.ne_of_lt hi]

-- A history with an initial disposition and one with a learned disposition
-- can reach exactly the same state. No deterministic future interaction
-- starting from that state can distinguish the two pasts.
def present (initial lesson : Bool) := initial || lesson

theorem inherited_or_acquired {Answer : Type} (experiment : Bool → Answer) :
    experiment (present true false) = experiment (present false true) := rfl

-- Supplemental probe design. One count with ±1 reading error cannot
-- distinguish adjacent attainable overlaps for any binary response table.
def Binary (t : Table) : Prop :=
  (t.t00 = 0 ∨ t.t00 = 1) ∧ (t.t01 = 0 ∨ t.t01 = 1) ∧
  (t.t10 = 0 ∨ t.t10 = 1) ∧ (t.t11 = 0 ∨ t.t11 = 1)

def Near (r v : Int) := v-1 ≤ r ∧ r ≤ v+1

theorem noisy_binary (t : Table) (ht : Binary t) (n a b x : Int) :
    ∃ r, Near r (dot t (cells n a b x)) ∧ Near r (dot t (cells n a b (x+1))) := by
  have hm : -2 ≤ mixed t ∧ mixed t ≤ 2 := by
    unfold Binary at ht
    unfold mixed
    omega
  simp only [affine,Int.mul_add,Int.mul_one,Near]
  refine ⟨if 0 ≤ mixed t then offset t n a b + mixed t*x + 1
           else offset t n a b + mixed t*x - 1, ?_⟩
  split <;> omega

-- Counting all joint positives with weight three under a fixed *final*
-- one-unit reporting error changes the instrument's signal-to-error ratio.
theorem weighted_joint (x y r : Int) (hx : Near r (3*x)) (hy : Near r (3*y)) : x = y := by
  unfold Near at *
  omega

end AffinityVI
#print axioms AffinityVI.panel_iff
#print axioms AffinityVI.realize
#print axioms AffinityVI.affine
#print axioms AffinityVI.same_reading
#print axioms AffinityVI.criterion
#print axioms AffinityVI.local_criterion
#print axioms AffinityVI.joint_suffices
#print axioms AffinityVI.equal_rates_hidden_gains
#print axioms AffinityVI.full_reversal
#print axioms AffinityVI.control_append
#print axioms AffinityVI.exceptional_twin
#print axioms AffinityVI.one_bound
#print axioms AffinityVI.direction_survives
#print axioms AffinityVI.transferable_iff
#print axioms AffinityVI.target_outside_panel
#print axioms AffinityVI.inherited_or_acquired
#print axioms AffinityVI.noisy_binary
#print axioms AffinityVI.weighted_joint
