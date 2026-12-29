import Std

namespace Evolution

-- Integer weights allow arbitrary common denominators after rescaling.
structure Weights where
  p : Int
  c : Int
  o : Int
  g : Int
  deriving DecidableEq

def total (w : Weights) := w.p + w.c + w.o + w.g
def a (w : Weights) := 4*w.p + 2*w.c + w.o
def b (w : Weights) := 4*w.c + w.o
def c (w : Weights) := 4*w.o
def d (w : Weights) := 2*w.c + 3*w.o + 3*w.g

-- An indifference price is a signed score difference.
theorem toll (u v t : Int) :
    u - max t 0 = v - max (-t) 0 ↔ t = u - v := by omega

-- Three independent price differences plus the mass determine all
-- coordinates without a small grid restriction.
theorem recover (u v : Weights)
    (mass : total u = total v)
    (ab : a u - b u = a v - b v)
    (ac : a u - c u = a v - c v)
    (ad : a u - d u = a v - d v) : u = v := by
  cases u
  cases v
  simp only [total, a, b, c, d] at *
  congr 1 <;> omega

def valid (u : Weights) :=
  0 ≤ u.p ∧ 0 ≤ u.c ∧ 0 ≤ u.o ∧ 0 ≤ u.g

-- Even AB and AC alone identify a small integer simplex. At mass 17
-- the ambiguity is real, even with exact indifference points.
private theorem narrow (z k : Int) (lo : -17 < z) (hi : z < 17)
    (eq : z = 17*k) : z = 0 := by omega

theorem small (u v : Weights) (hu : valid u) (hv : valid v)
    (mass : total u = total v) (bounded : total u < 17)
    (ab : a u - b u = a v - b v)
    (ac : a u - c u = a v - c v) : u = v := by
  simp only [valid, total, a, b, c] at *
  have eq : u.g-v.g = 17*(-6*(u.p-v.p)-(u.g-v.g)) := by omega
  have zero := narrow (u.g-v.g) (-6*(u.p-v.p)-(u.g-v.g)) (by omega) (by omega) eq
  have hp : u.p = v.p := by omega
  have hc : u.c = v.c := by omega
  have ho : u.o = v.o := by omega
  have hg : u.g = v.g := by omega
  cases u
  cases v
  simp_all

def left : Weights := ⟨3,6,8,0⟩
def right : Weights := ⟨0,0,0,17⟩
theorem alias17 :
    total left = 17 ∧ total right = 17 ∧ left ≠ right ∧
    a left - b left = a right - b right ∧
    a left - c left = a right - c right ∧
    a left - d left ≠ a right - d right := by decide

def wp : Weights := ⟨3,1,1,1⟩
def wc : Weights := ⟨1,3,1,1⟩
def wo : Weights := ⟨1,1,3,1⟩
def wg : Weights := ⟨1,1,1,3⟩

def firstWins (x y z t : Int) := x > y ∧ x > z ∧ x > t

theorem freeCollision :
    firstWins (d wo) (a wo) (b wo) (c wo) ∧
    firstWins (d wg) (a wg) (b wg) (c wg) := by
  unfold firstWins
  decide

theorem separation (t : Int) :
    (firstWins (a wp) (b wp) (c wp) (d wp-t) ∧
     firstWins (b wc) (a wc) (c wc) (d wc-t) ∧
     firstWins (c wo) (a wo) (b wo) (d wo-t) ∧
     firstWins (d wg-t) (a wg) (b wg) (c wg)) ↔
     3 ≤ t ∧ t ≤ 6 := by
  simp only [firstWins, a, b, c, d, wp, wc, wo, wg]
  omega

-- A fixed score with state (consequences, latest event) exactly
-- reproduces the recency weighting. Prices can be arbitrary.
inductive Event where
  | P | C | O | G
open Event

def recent : Event → Weights
  | P => wp
  | C => wc
  | O => wo
  | G => wg

def select (x : Weights) : Event → Int
  | P => x.p
  | C => x.c
  | O => x.o
  | G => x.g

def dot (x w : Weights) := x.p*w.p + x.c*w.c + x.o*w.o + x.g*w.g

theorem fixedState (x : Weights) (e : Event) (price : Int) :
    dot x (recent e) - price = total x + 2*select x e - price := by
  cases e <;> simp [dot, total, recent, wp, wc, wo, wg, select] <;> omega

-- The next panel concerns the effect of a reservation, relative to
-- doing nothing, on process versus service continuity.
def process (power bill localSite : Bool) := power && bill && localSite
def service (power bill localSite replacement : Bool) :=
  process power bill localSite && !replacement

theorem handoff (p b l r : Bool) :
    process p b l ≠ service p b l r ↔ (p && b && l && r) = true := by
  cases p <;> cases b <;> cases l <;> cases r <;> decide

theorem noPlacement (buy : Bool → Bool → Bool) :
    ¬ (∀ p b l, buy p b = process p b l) := by
  intro h
  have f := h true true false
  have t := h true true true
  simp [process] at f t
  simp [f] at t

theorem noHandoff (buy : Bool → Bool → Bool → Bool) :
    ¬ (∀ p b l r, buy p b l = service p b l r) := by
  intro h
  have f := h true true true false
  have t := h true true true true
  simp [service, process] at f t
  simp [f] at t

-- Equal prior on r. Within an informative support cell the price is 1
-- and the gain is 4. False positives cost 1, false negatives cost 3.
def regret (buy useful : Bool) : Nat :=
  if buy == useful then 0 else if buy then 1 else 3

theorem bestConstant (buy : Bool) :
    1 ≤ regret buy true + regret buy false ∧
    (regret buy true + regret buy false = 1 ↔ buy = true) := by
  cases buy <;> decide

-- For a symmetric report with f errors per n trials of each truth,
-- following the report beats always reserving below error 1/4.
def reportLoss (n f : Nat) (onFailure onSuccess : Bool) :=
  (n-f)*regret onFailure true + f*regret onSuccess true +
    f*regret onFailure false + (n-f)*regret onSuccess false

theorem report (n f : Nat) (h : 2*f ≤ n) (x y : Bool) :
    reportLoss n f true false = 4*f ∧ reportLoss n f true true = n ∧
    min (4*f) n ≤ reportLoss n f x y := by
  cases x <;> cases y <;> simp [reportLoss, regret] <;> omega

#print axioms toll
#print axioms recover
#print axioms small
#print axioms alias17
#print axioms freeCollision
#print axioms separation
#print axioms fixedState
#print axioms handoff
#print axioms noPlacement
#print axioms noHandoff
#print axioms bestConstant
#print axioms report
end Evolution
