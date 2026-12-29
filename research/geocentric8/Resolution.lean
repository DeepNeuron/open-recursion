import Std
namespace Resolution

/- Units are integer multiples of 1/64 of an information pair.
   An exact tie admits either answer. True means take the bonus. -/
def allowed (x p : Nat) (y : Bool) : Prop := if y then p ≤ x else x ≤ p

def reachable (a r x : Nat) := x ≤ a + r ∧ a ≤ x + r
def possible (a r p : Nat) (y : Bool) :=
  ∃ x, reachable a r x ∧ allowed x p y

def resolves (a b r p : Nat) := ¬ ∃ y, possible a r p y ∧ possible b r p y

theorem endpoints (a r p : Nat) :
    (possible a r p true ↔ p ≤ a+r) ∧ (possible a r p false ↔ a ≤ p+r) := by
  simp only [possible, reachable, allowed, if_true, Bool.false_eq_true, if_false]
  constructor
  · constructor
    · rintro ⟨x, ⟨h, _⟩, g⟩; omega
    · intro h; exact ⟨a+r, by omega⟩
  · constructor
    · rintro ⟨x, ⟨_, h⟩, g⟩; omega
    · intro h; exact ⟨a-r, by omega⟩

theorem strict_gap (a b r p : Nat) (ord : a ≤ b) :
    resolves a b r p ↔ a+r < p ∧ p+r < b := by
  simp only [resolves, Bool.exists_bool, (endpoints a r p).1, (endpoints a r p).2,
    (endpoints b r p).1, (endpoints b r p).2]
  omega

/-- Earliest grid point strictly above the lower reachable interval. -/
def nextPoint (a r step : Nat) := ((a+r)/step+1)*step

theorem grid (a b r step : Nat) (ord : a ≤ b) (pos : step > 0) :
    (∃ k, resolves a b r (k*step)) ↔ nextPoint a r step + r < b := by
  constructor
  · rintro ⟨k,h⟩
    obtain ⟨lo,hi⟩ := (strict_gap _ _ _ _ ord).mp h
    have bound := (Nat.div_lt_iff_lt_mul pos).mpr lo
    have le := Nat.mul_le_mul_right step (show (a+r)/step+1 ≤ k from bound)
    unfold nextPoint
    omega
  · intro h
    refine ⟨(a+r)/step+1, (strict_gap _ _ _ _ ord).mpr ⟨?_,h⟩⟩
    exact (Nat.div_lt_iff_lt_mul pos).mp (Nat.lt_succ_self _)

theorem speed_limit (a b r : Nat) (ord : a ≤ b) :
    (∃ price, resolves a b r price) ↔ a+2*r+1 < b := by
  constructor
  · rintro ⟨price,h⟩
    have := (strict_gap _ _ _ _ ord).mp h
    omega
  · intro h
    exact ⟨a+r+1, (strict_gap _ _ _ _ ord).mpr (by omega)⟩

/-- For an unknown alignment, a gap strictly wider than one grid
    step plus both drift radii always works. Exactly that wide can fail. -/
theorem spacing (a b r step : Nat) (pos : step > 0) (wide : a+2*r+step < b) :
    ∃ k, resolves a b r (k*step) := by
  apply (grid a b r step (by omega) pos).mpr
  unfold nextPoint
  rw [Nat.add_mul, Nat.one_mul]
  have := Nat.div_mul_le_self (a+r) step
  omega

theorem sharp (a r step n : Nat) (pos : step > 0) (aligned : a+r = n*step) :
    ¬ ∃ k, resolves a (a+2*r+step) r (k*step) := by
  rw [grid _ _ _ _ (by omega) pos]
  unfold nextPoint
  rw [aligned, Nat.mul_div_cancel _ pos, Nat.add_mul, Nat.one_mul]
  omega

/-- An exact finite example. Waiting one additional tick makes the
    smaller step worse even when every multiple of that step is available. -/
theorem late :
    (∃ k, resolves 0 24 (2*3) (k*16)) ∧ ¬ (∃ k, resolves 0 24 (3*3) (k*8)) := by
  rw [grid _ _ _ _ (by decide) (by decide), grid _ _ _ _ (by decide) (by decide)]
  decide

end Resolution

namespace Resolution

/-- The same two trajectories and reply function work against every
    adaptive choice of admissible time and price, even over multiple tests. -/
def path (start v : Nat) (x : Nat → Nat) : Prop :=
  x 0 = start ∧ ∀ t, reachable (x t) v (x (t+1))

def common (a b v : Nat) (menu : Nat → Nat → Prop) : Prop :=
  ∃ x y : Nat → Nat, path a v x ∧ path b v y ∧
    ∃ reply : Nat → Nat → Bool, ∀ t p, menu t p →
      allowed (x t) p (reply t p) ∧ allowed (y t) p (reply t p)

theorem radius (a v : Nat) (x : Nat → Nat) (h : path a v x) (t : Nat) :
    reachable a (v*t) (x t) := by
  induction t with
  | zero => simp [reachable,h.1]
  | succ t ih =>
    have hs := h.2 t
    unfold reachable at *
    rw [Nat.mul_succ]
    omega

theorem adaptive (a b v : Nat) (ord : a ≤ b) (menu : Nat → Nat → Prop) :
    common a b v menu ↔ ¬ ∃ t p, menu t p ∧ resolves a b (v*t) p := by
  constructor
  · rintro ⟨x,y,px,py,reply,e⟩ ⟨t,p,ok,sep⟩
    obtain ⟨hx,hy⟩ := e t p ok
    exact sep ⟨reply t p, ⟨x t, radius a v x px t, hx⟩, ⟨y t, radius b v y py t,hy⟩⟩
  · intro none
    let m := (a+b)/2
    let x := fun t => min m (a+v*t)
    let y := fun t => max m (b-v*t)
    have px : path a v x := by
      constructor
      · simp [x,m]; omega
      · intro t; simp only [reachable,x,Nat.mul_succ]; omega
    have py : path b v y := by
      constructor
      · simp [y,m]; omega
      · intro t; simp only [reachable,y,Nat.mul_succ]; omega
    refine ⟨x,y,px,py,fun t p => decide (p ≤ x t), ?_⟩
    intro t p ok
    have noGap : ¬ (a+v*t < p ∧ p+v*t < b) :=
      fun z => none ⟨t,p,ok,(strict_gap _ _ _ _ ord).mpr z⟩
    by_cases le : p ≤ x t
    · simp [le,allowed]
      simp only [x,y,m] at *
      omega
    · simp [le,allowed]
      simp only [x,y,m] at *
      omega

/-- The map is a deterministic transformation of public inputs. It can
    simplify a decision without separating two identical observations. -/
theorem map_compile {X M A : Type} (derive : X → M) (choose : X → M → A) :
    ∃ raw : X → A, ∀ x, raw x = choose x (derive x) :=
  ⟨fun x => choose x (derive x), fun _ => rfl⟩

/-- Without a constraint linking experience to observables, any possible
    record is compatible with both latent assignments. -/
theorem unlinked {Record : Type} (ok : Bool → Record → Prop)
    (free : ∀ r, ok true r ↔ ok false r) (r : Record) (h : ok true r) :
    ¬ ∃ decode : Record → Bool, ∀ e, ok e r → decode r = e := by
  rintro ⟨decode, correct⟩
  have bad := (correct true h).symm.trans (correct false ((free r).mp h))
  contradiction

#print axioms strict_gap
#print axioms grid
#print axioms speed_limit
#print axioms spacing
#print axioms sharp
#print axioms late
#print axioms adaptive
#print axioms map_compile
#print axioms unlinked
end Resolution
