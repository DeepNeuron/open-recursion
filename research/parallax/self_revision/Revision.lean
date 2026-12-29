import Std

namespace Revision

/- Bits are expressed relative to the prior. True means "changed".
   A world says exactly which prior answers were wrong. -/
abbrev Report (ι : Type) := ι → Bool

variable {ι : Type} (F : Report ι → Prop)

def Sub (x y : Report ι) := ∀ i, x i = true → y i = true
def Safe (x : Report ι) := ∀ w, F w → ∀ i, w i = false → x i = false

noncomputable def common : Report ι := by
  classical
  exact fun i => decide (∀ w, F w → w i = true)

theorem common_bit (i : ι) : common F i = true ↔ ∀ w, F w → w i = true := by
  classical
  simp [common]

theorem safe_iff (x : Report ι) : Safe F x ↔ Sub x (common F) := by
  constructor
  · intro h i hx
    apply (common_bit F i).mpr
    intro w hw
    cases e : w i with
    | true => rfl
    | false => exact False.elim (by rw [h w hw i e] at hx; contradiction)
  · intro h w hw i e
    cases hx : x i with
    | false => rfl
    | true => exact False.elim (by rw [(common_bit F i).mp (h i hx) w hw] at e; contradiction)

-- An immediate coherent answer accepting all observations must itself be in F.
theorem coherent_safe_iff : (∃ x, F x ∧ Safe F x) ↔ F (common F) := by
  constructor
  · rintro ⟨x, hx, hs⟩
    have eq : x = common F := by
      funext i
      have forward := (safe_iff F x).mp hs i
      have back := fun h => (common_bit F i).mp h x hx
      cases a : x i <;> cases b : common F i <;> simp_all
    exact eq ▸ hx
  · intro h
    exact ⟨_, h, (safe_iff F _).mpr (fun _ hi => hi)⟩

-- Narrowing the possibilities can add corrections without undoing any.
theorem refine {G : Report ι → Prop} (h : ∀ w, G w → F w) :
    Sub (common F) (common G) := by
  intro i hi
  exact (common_bit G i).mpr fun w hw => (common_bit F i).mp hi w (h w hw)

theorem identified (w : Report ι) : common (fun x => x = w) = w := by
  funext i
  have h := common_bit (fun x => x = w) i
  simp only [forall_eq] at h
  cases a : common (fun x => x = w) i <;> cases b : w i <;> simp_all

-- A forced edit repairs an error and leaves every previously right bit right.
theorem repair (w : Report ι) (hw : F w) (j : ι) (hj : ∀ v, F v → v j = true) :
    common F j = w j ∧ w j = true ∧ ∀ i, w i = false → common F i = false := by
  have e := hj w hw
  exact ⟨((common_bit F j).mpr hj).trans e.symm, e,
    (safe_iff F _).mpr (fun _ hi => hi) w hw⟩

namespace Switches

structure State where
  a : Bool
  b : Bool
  c : Bool
  d : Bool
  z : Bool
deriving DecidableEq

def prior : State := ⟨false, false, false, false, false⟩
def mid   : State := ⟨true, true, false, false, false⟩
def left  : State := ⟨true, true, false, false, true⟩
def both  : State := ⟨true, true, true, true, false⟩

def diff (a b : Bool) : Nat := if a = b then 0 else 1
def dist (x y : State) : Nat :=
  diff x.a y.a + diff x.b y.b + diff x.c y.c + diff x.d y.d + diff x.z y.z
def debt (x : State) := diff x.a x.b + diff x.c x.d + diff x.z (x.a != x.c)
def keeps (x w : State) : Bool :=
  (!x.a || w.a) && (!x.b || w.b) && (!x.c || w.c) && (!x.d || w.d) && (!x.z || w.z)

theorem observation (x : State) :
    (x.a = true ∧ debt x = 0) ↔ x = left ∨ x = both := by
  rcases x with ⟨_|_, _|_, _|_, _|_, _|_⟩ <;> decide

theorem first_answer (x : State) :
    (x.a = true ∧ keeps x left ∧ keeps x both ∧ debt x ≤ 1) ↔ x = mid := by
  rcases x with ⟨_|_, _|_, _|_, _|_, _|_⟩ <;> decide

theorem staged :
    debt prior = 0 ∧ debt mid = 1 ∧ dist prior mid = 2 ∧
    ∀ w, w = left ∨ w = both →
      keeps mid w ∧ dist prior w = dist mid w + 2 ∧
      0 < dist mid w ∧ dist mid w ≤ 2 ∧ debt w = 0 := by
  refine ⟨rfl, rfl, rfl, ?_⟩
  rintro w (rfl | rfl) <;> decide

-- Even arbitrary detours, stalls and regressions cannot leave the prior
-- at zero debt if Z stays right and at most three bits change at once.
inductive Walk : State → Prop where
  | start : Walk prior
  | step {x y} : Walk x → dist x y ≤ 3 → y.z = false → debt y = 0 → Walk y

theorem trapped {x : State} (h : Walk x) : x = prior := by
  induction h with
  | start => rfl
  | @step x y _ cost flag ok ih =>
    subst x
    revert cost flag ok
    rcases y with ⟨_|_, _|_, _|_, _|_, _|_⟩ <;> decide

theorem no_route : ¬ Walk both := by
  intro h
  have := trapped h
  contradiction

theorem shortcut :
    debt prior = 0 ∧ debt left = 0 ∧ debt both = 0 ∧
    dist prior left = 3 ∧ dist left both = 3 ∧ dist prior both = 4 ∧
    keeps left both = false ∧ left.z ≠ both.z := by decide

-- Both answers accept A and incur the same debt. One worsens the left case.
theorem equal_debt :
    let bad : State := ⟨true, false, true, true, false⟩
    bad.a = mid.a ∧ debt bad = debt mid ∧
    dist mid left < dist prior left ∧ dist prior left < dist bad left ∧
    keeps bad left = false := by decide

end Switches

#print axioms safe_iff
#print axioms coherent_safe_iff
#print axioms refine
#print axioms identified
#print axioms repair
#print axioms Switches.observation
#print axioms Switches.first_answer
#print axioms Switches.staged
#print axioms Switches.trapped
#print axioms Switches.no_route
#print axioms Switches.shortcut
#print axioms Switches.equal_debt
end Revision
