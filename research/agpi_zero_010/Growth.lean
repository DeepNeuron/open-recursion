import Std

namespace Growth

inductive Size where
  | one | two | three | four
  deriving DecidableEq, Repr

open Size

/- Inputs are the computationally checked 009 frontier, summed over the
   two equally likely timing regimes. Price is paid once per state. -/
def fixed (n p : Nat) : Size → Nat
  | one => 328*n + 2*p
  | two => 120*n + 4*p
  | three => 85*n + 6*p
  | four => 50*n + 8*p

def optimal (n p : Nat) (k : Size) := ∀ j, fixed n p k ≤ fixed n p j

theorem thresholds (n p : Nat) :
    (optimal n p one ↔ 104*n ≤ p) ∧
    (optimal n p two ↔ 35*n ≤ 2*p ∧ p ≤ 104*n) ∧
    (optimal n p three ↔ 2*p = 35*n) ∧
    (optimal n p four ↔ 2*p ≤ 35*n) := by
  have splitAll (k : Size) : optimal n p k ↔
      fixed n p k ≤ fixed n p one ∧ fixed n p k ≤ fixed n p two ∧
      fixed n p k ≤ fixed n p three ∧ fixed n p k ≤ fixed n p four := by
    constructor
    · exact fun h => ⟨h one, h two, h three, h four⟩
    · rintro ⟨a,b,c,d⟩ j
      cases j <;> assumption
  simp only [splitAll, fixed]
  omega

/- One use and price ten. Correct forecasts have mass q out of d
   in each regime. f is fee times d, so a comparison uses scale 2d. -/
def early : Size → Nat
  | one => 174
  | two => 48
  | three => 56
  | four => 64

def late : Size → Nat
  | one => 174
  | two => 112
  | three => 89
  | four => 66

def paid (d q f : Nat) (a b : Size) :=
  q * (early a + late b) + (d-q) * (early b + late a) + 2*f

theorem baseline (d : Nat) (k : Size) : 130*d ≤ d * (early k + late k) := by
  cases k <;> simp [early, late] <;> omega

theorem forecast (d q f : Nat) (valid : q ≤ d) (aligned : d ≤ 2*q) :
    (∃ a b, paid d q f a b < 130*d) ↔ 46*d + 2*f < 62*q := by
  constructor
  · rintro ⟨a,b,h⟩
    cases a <;> cases b <;> simp [paid, early, late] at h <;> omega
  · intro h
    refine ⟨two, four, ?_⟩
    simp [paid, early, late]
    omega

theorem primary (a b : Size) :
    1242 ≤ paid 10 9 20 a b ∧ (paid 10 9 20 a b = 1242 ↔ a = two ∧ b = four) := by
  cases a <;> cases b <;> decide

theorem mirror (d q f : Nat) (valid : q ≤ d) (a b : Size) :
    paid d (d-q) f a b = paid d q f b a := by
  unfold paid
  rw [show d - (d-q) = q by omega, Nat.add_comm ((d-q) * _)]

/- Only single-locus mutations. A fixed rule ignores b. A single step
   cannot change both the buy flag and a. This relaxed relation even
   allows arbitrary changes to b and jumps across multiple sizes. -/
structure Rule where
  buy : Bool
  a : Size
  b : Size

def bill (r : Rule) :=
  if r.buy then paid 10 9 20 r.a r.b else 10 * (early r.a + late r.a)

def plateau (r : Rule) := r.buy = false ∧ r.a = four

theorem barrier (r s : Rule) (h : plateau r)
    (step : r.buy = s.buy ∨ r.a = s.a) (cheap : bill s < 1340) : plateau s := by
  obtain ⟨u,v⟩ := h
  rw [u, v] at step
  obtain ⟨flag,a,b⟩ := s
  cases flag <;> cases a <;> cases b <;>
    simp_all [plateau, bill, paid, early, late]

theorem bridge :
    bill ⟨false, four, four⟩ = 1300 ∧ bill ⟨true, four, four⟩ = 1340 ∧
    bill ⟨true, three, four⟩ = 1291 ∧ bill ⟨true, two, four⟩ = 1242 := by decide

end Growth

namespace Reconstruction

abbrev Pair := Bool × Bool
def survivor (x : Pair) (i : Bool) := if i then x.2 else x.1
def parity (x : Pair) := xor x.1 x.2
def rebuild (c i v : Bool) : Pair := if i then (xor v c, v) else (v, xor v c)

theorem substitute (x : Pair) (i : Bool) :
    rebuild (parity x) i (survivor x i) = x := by
  obtain ⟨a,b⟩ := x
  cases i <;> cases a <;> cases b <;> rfl

theorem wrong (x : Pair) (i : Bool) :
    rebuild (parity x) i (!(survivor x i)) ≠ x := by
  obtain ⟨a,b⟩ := x
  cases i <;> cases a <;> cases b <;> decide

theorem opposite {a b : Bool} (e : a ≠ b) : b = !a := by
  cases a <;> cases b <;> simp_all

theorem forced (code : Pair → Bool) (decode : Bool → Bool → Bool → Pair)
    (good : ∀ x i, decode (code x) i (survivor x i) = x) :
    ∀ x, code x = xor (code (false,false)) (parity x) := by
  have sep (x y : Pair) (i : Bool) (hs : survivor x i = survivor y i)
      (ne : x ≠ y) : code x ≠ code y := by
    intro eq
    apply ne
    exact (good x i).symm.trans (by rw [eq, hs, good])
  have a := sep (false,false) (true,false) true rfl (by decide)
  have b := sep (false,false) (false,true) false rfl (by decide)
  have c := sep (true,false) (true,true) false rfl (by decide)
  rintro ⟨u,v⟩
  cases u <;> cases v <;> simp [parity, opposite c, opposite a, opposite b]

/- An arbitrary decoder can absorb any amount of deterministic computation. -/
theorem noSource (code : Pair → Bool) (decode : Bool → Pair) :
    ¬ ∀ x, decode (code x) = x := by
  intro good
  have inj (x y : Pair) (e : code x = code y) : x = y :=
    (good x).symm.trans ((congrArg decode e).trans (good y))
  have a : code (false,false) ≠ code (true,false) := fun e => (by decide : (false,false) ≠ (true,false)) (inj _ _ e)
  have b : code (false,false) ≠ code (false,true) := fun e => (by decide : (false,false) ≠ (false,true)) (inj _ _ e)
  have c : code (true,false) ≠ code (false,true) := fun e => (by decide : (true,false) ≠ (false,true)) (inj _ _ e)
  exact c ((opposite a).trans (opposite b).symm)

end Reconstruction

#print axioms Growth.thresholds
#print axioms Growth.baseline
#print axioms Growth.forecast
#print axioms Growth.primary
#print axioms Growth.mirror
#print axioms Growth.barrier
#print axioms Growth.bridge
#print axioms Reconstruction.substitute
#print axioms Reconstruction.wrong
#print axioms Reconstruction.forced
#print axioms Reconstruction.noSource
