import Std

namespace Irreversibility

variable {H M : Type}

/-- Every history and both hidden faults are in support. -/
def Decodes (m : H → M) (f : H → Bool) : Prop :=
  ∃ d : M → Bool → Bool, ∀ h x, d (m h) (x ^^ f h) = x

def Preserves (m : H → M) (f : H → Bool) : Prop :=
  ∀ i j, m i = m j → f i = f j

/-- The two worlds (i,f i) and (j,f j) both give the same reading false. -/
theorem exact_iff (m : H → M) (f : H → Bool) :
    Decodes m f ↔ Preserves m f := by
  constructor
  · rintro ⟨d, hd⟩ i j hij
    have hi := hd i (f i)
    have hj := hd j (f j)
    simp only [Bool.xor_self, hij] at hi hj
    exact hi.symm.trans hj
  · intro keep
    classical
    let bit := fun z => decide (∃ i, m i = z ∧ f i = true)
    have correct : ∀ h, bit (m h) = f h := by
      intro h
      have he : (∃ i, m i = m h ∧ f i = true) ↔ f h = true := by
        constructor
        · rintro ⟨i, hi, hf⟩
          exact (keep i h hi).symm.trans hf
        · exact fun hf => ⟨h, rfl, hf⟩
      simp [bit, he]
    refine ⟨fun z y => y ^^ bit z, ?_⟩
    intro h x
    change ((x ^^ f h) ^^ bit (m h)) = x
    rw [correct]
    cases x <;> cases f h <;> rfl

/-- Postprocessing the retained record cannot split a merged pair. -/
theorem no_repair {N : Type} (m : H → M) (f : H → Bool) (g : M → N)
    (i j : H) (merged : m i = m j) (apart : f i ≠ f j) :
    ¬ Decodes (g ∘ m) f := by
  intro hd
  exact apart ((exact_iff _ _).mp hd i j (congrArg g merged))

/-- The decoder can be selected after the public law is announced. -/
theorem robust_iff (m : H → M) (family : (H → Bool) → Prop)
    (sep : ∀ i j, i ≠ j → ∃ f, family f ∧ f i ≠ f j) :
    (∀ f, family f → Decodes m f) ↔ (∀ i j, m i = m j → i = j) := by
  constructor
  · intro good i j eq
    apply Classical.byContradiction
    intro ne
    obtain ⟨f, hf, apart⟩ := sep i j ne
    exact apart ((exact_iff _ _).mp (good f hf) i j eq)
  · intro inj f _
    exact (exact_iff _ _).mpr fun i j eq => congrArg f (inj i j eq)

/-- Instantiation for four bits. Four balanced coordinate laws already separate. -/
abbrev History := Bool × Bool × Bool × Bool

def bits : List Bool := [false, true]

def histories : List History :=
  bits.flatMap fun a => bits.flatMap fun b =>
    bits.flatMap fun c => bits.map fun d => (a,b,c,d)

def balanced (f : History → Bool) := (histories.filter f).length = 8

theorem all_balanced (m : History → M) :
    (∀ f, balanced f → Decodes m f) ↔ (∀ i j, m i = m j → i = j) := by
  apply robust_iff
  rintro ⟨a,b,c,d⟩ ⟨w,x,y,z⟩ ne
  by_cases ha : a = w
  · by_cases hb : b = x
    · by_cases hc : c = y
      · refine ⟨fun h => h.2.2.2, by unfold balanced; decide, ?_⟩
        intro hd
        exact ne (by simp_all)
      · exact ⟨fun h => h.2.2.1, by unfold balanced; decide, hc⟩
    · exact ⟨fun h => h.2.1, by unfold balanced; decide, hb⟩
  · exact ⟨fun h => h.1, by unfold balanced; decide, ha⟩

/-- One observation cell. p and q count the two possible hidden faults.
Regret is measured against earning +16. The three terms correspond to
routing correctly, guessing false and guessing true. -/
def regret (p q : Nat) := min (16 * (p+q)) (min (32*q) (32*p))

theorem exact_loss (p q : Nat) : regret p q = 32 * min p q := by
  unfold regret
  omega

/-- The read supplies the full history in time. The fee is the aggregate
read charge for this observation cell. The read must be feasible. -/
theorem value_of_archive (p q fee : Nat) :
    min (regret p q) fee = if 32 * min p q > fee then fee else 32 * min p q := by
  rw [exact_loss]
  split <;> omega

/-- Sensitivity to arrival. Out of n equal-weight cases, k have the
drawn assay. Dormant receives 16-5 on arrival, paying rent 6 always.
Present receives zero gross either way and pays 3 always. -/
theorem arrival (k n : Int) :
    11*k - 6*n > 0 - 3*n ↔ 11*k > 3*n := by omega

/-- Every timely archived case can mimic full with one credit to spare.
This ordering is imposed by the prices, regardless of the calibration. -/
theorem priced_dominance (n : Int) (best : Int) (feasible : best ≥ 16*n - (6+5)*n) :
    best ≥ (16*n - 12*n) + n := by omega

/-- In an odd cell the two fault counts cannot tie. This lower bound on
gross value is per reading, before normalization. -/
theorem parity_floor (p q : Nat) :
    regret p q + 16 * ((p+q) % 2) ≤ 16 * (p+q) := by
  rw [exact_loss]
  omega

theorem tight_floor (n : Nat) :
    regret (n / 2) (n - n / 2) + 16 * (n % 2) = 16*n := by
  rw [exact_loss]
  omega

#print axioms parity_floor
#print axioms tight_floor

/-- Comparison with a blind, risk-neutral guess of mean zero. -/
theorem blind_arrival (k n : Int) :
    11*k - 6*n > 0 ↔ 11*k > 6*n := by omega

#print axioms priced_dominance
#print axioms blind_arrival
#print axioms exact_iff
#print axioms no_repair
#print axioms all_balanced
#print axioms exact_loss
#print axioms value_of_archive
#print axioms arrival
end Irreversibility
