import Std

namespace Unknown

-- Exact integer readings, normalized coordinates. Old spring and drag switches.
def old (cube square : Bool) (x v : Int) :=
  (if cube then x^3 else x) + (if square then v^2 else v)

def Fits (f : Int → Int → Int) :=
  f 0 2 = 2 ∧ f 1 0 = 1 ∧ f 2 0 = 2

theorem passive_old (c d : Bool) : Fits (old c d) ↔ c = false ∧ d = false := by
  cases c <;> cases d <;> simp [Fits, old]

def Feasible (y e : Int) :=
  ∃ c d, Fits (old c d) ∧ old c d 3 2 - e ≤ y ∧ y ≤ old c d 3 2 + e

theorem rejection (y e : Int) :
    Feasible y e ↔ 5-e ≤ y ∧ y ≤ 5+e := by
  constructor
  · rintro ⟨c,d,h,l,u⟩
    obtain ⟨rfl,rfl⟩ := (passive_old c d).mp h
    exact ⟨l,u⟩
  · exact fun h => ⟨false,false,(passive_old ..).mpr ⟨rfl,rfl⟩,h⟩

theorem fault_threshold (e : Int) : Feasible 11 e ↔ 6 ≤ e := by
  rw [rejection]
  omega

-- Write the polynomial in Horner form so specialization stays linear.
def law (a b c x v : Int) := ((c*x-b)*x+a)*x+v
def hidden (k : Int) := law (1+2*k) (3*k) k

theorem passive_cubic (a b c : Int) :
    Fits (law a b c) ↔ a = 1+2*c ∧ b = 3*c := by
  simp [Fits, law]
  omega

theorem all_fit (k : Int) : Fits (hidden k) :=
  (passive_cubic ..).mpr ⟨rfl,rfl⟩

theorem reading (k : Int) : hidden k 3 2 = 5+6*k := by
  simp [hidden,law]
  omega

-- All coefficients are arbitrary integers here, not just digit choices.
theorem identify (a b c k : Int) :
    Fits (law a b c) ∧ law a b c 3 2 = 5+6*k ↔
    a = 1+2*k ∧ b = 3*k ∧ c = k := by
  rw [passive_cubic]
  simp [law]
  omega

theorem menu (k j : Int) :
    hidden k 1 4 = hidden j 1 4 ∧ hidden k 2 3 = hidden j 2 3 ∧
    (hidden k 3 2 = hidden j 3 2 ↔ k = j) := by
  simp [hidden,law]
  omega

theorem holdouts (k : Int) :
    hidden k 4 1 = 5+24*k ∧ hidden k 5 3 = 8+60*k := by
  simp [hidden,law]
  omega

-- A noisy observation may exclude all old laws without selecting a new one.
def possible (k y e : Int) :=
  hidden k 3 2 - e ≤ y ∧ y ≤ hidden k 3 2 + e

theorem resolution (j k y e : Int) (h : e < 3)
    (l : possible j y e) (r : possible k y e) : j = k := by
  unfold possible at l r
  rw [reading] at l r
  omega

theorem detect_without_repair :
    ¬ Feasible 14 3 ∧ possible 1 14 3 ∧ possible 2 14 3 := by
  rw [rejection]
  unfold possible
  decide

def quartic (x v : Int) := hidden 1 x v + x*(x-1)*(x-2)*(x-3)
def sixth (x v : Int) := hidden 1 x v +
  x*(x-1)*(x-2)*(x-3)*(x-4)*(x-5)

theorem fourth_degree :
    Fits quartic ∧ quartic 3 2 = hidden 1 3 2 ∧ quartic 4 1 ≠ hidden 1 4 1 := by
  unfold Fits
  decide

theorem beyond_holdouts :
    Fits sixth ∧ sixth 3 2 = hidden 1 3 2 ∧ sixth 4 1 = hidden 1 4 1 ∧
    sixth 5 3 = hidden 1 5 3 ∧ sixth 6 0 = hidden 1 6 0 + 720 := by
  unfold Fits
  decide

-- Any finite transcript of integer displacements leaves a polynomial rival.
-- Each velocity at a sampled displacement is matched, even if chosen adaptively.
def vanish : List Int → Int → Int
  | [], _ => 1
  | d :: ds, x => (x-d)*vanish ds x

theorem roots (ds : List Int) (x : Int) : vanish ds x = 0 ↔ x ∈ ds := by
  induction ds with
  | nil => simp [vanish]
  | cons d ds ih => simp [vanish, Int.mul_eq_zero, ih, show x - d = 0 ↔ x = d by omega]

theorem fresh (ds : List Int) : ∃ x : Int, 0 < x ∧ ∀ d ∈ ds, d < x := by
  induction ds with
  | nil => exact ⟨1, by decide, by simp⟩
  | cons d ds ih =>
    obtain ⟨x,hx,upper⟩ := ih
    refine ⟨max x (d+1), by omega, ?_⟩
    intro a ha
    rcases List.mem_cons.mp ha with rfl | mem
    · omega
    · have := upper a mem
      omega

theorem finite_blind_spot (ds : List Int) (f : Int → Int → Int) :
    (∀ x ∈ ds, ∀ v, f x v + vanish ds x = f x v) ∧
    ∃ x : Int, 0 < x ∧ ∀ v, f x v + vanish ds x ≠ f x v := by
  constructor
  · intro x hx v
    rw [(roots ds x).mpr hx, Int.add_zero]
  · obtain ⟨x,hx,upper⟩ := fresh ds
    have h : vanish ds x ≠ 0 := by
      intro bad
      have := upper x ((roots ds x).mp bad)
      omega
    exact ⟨x,hx,fun v => by omega⟩

-- A constant proposal cannot match both omitted worlds even if one
-- ignores its formula and checks only the first held-out observation.
theorem unresponsive (f : Int → Int → Int) :
    ¬ (f 4 1 = hidden 1 4 1 ∧ f 4 1 = hidden 2 4 1) := by
  rw [(holdouts 1).1,(holdouts 2).1]
  omega

#print axioms unresponsive
#print axioms finite_blind_spot
#print axioms passive_old
#print axioms rejection
#print axioms fault_threshold
#print axioms passive_cubic
#print axioms all_fit
#print axioms reading
#print axioms identify
#print axioms menu
#print axioms holdouts
#print axioms resolution
#print axioms detect_without_repair
#print axioms fourth_degree
#print axioms beyond_holdouts
end Unknown
