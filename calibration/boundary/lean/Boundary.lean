import Std

/-! Small proposed certificates, deliberately not a proof of agency,
thermodynamic closure, or the Python implementation. -/

namespace Boundary

def nextEnergy (e intake sink : Nat) : Nat := e + intake - sink

theorem balance (e intake sink : Nat) (h : sink ≤ e + intake) :
    nextEnergy e intake sink + sink = e + intake := by
  unfold nextEnergy
  omega

-- Every three inputs mapped into two physical symbols have a collision.
theorem binary_collision (a b c : Bool) :
    a = b ∨ a = c ∨ b = c := by
  cases a <;> cases b <;> cases c <;> decide

-- No deterministic encoder/decoder with just one binary physical symbol
-- can exactly reconstruct three distinguishable target values.
theorem no_perfect_three (enc : Nat → Bool) (dec : Bool → Nat)
    (h0 : dec (enc 0) = 0) (h1 : dec (enc 1) = 1)
    (h2 : dec (enc 2) = 2) : False := by
  rcases binary_collision (enc 0) (enc 1) (enc 2) with h | h | h
  · have hd := congrArg dec h
    omega
  · have hd := congrArg dec h
    omega
  · have hd := congrArg dec h
    omega

-- Count at most one exact reconstruction per code, given the injectivity
-- of successful targets into deterministic decoder symbols. This is a
-- counting sublemma, not a formalization of arbitrary physical computing.
def successfulCodes : List Bool → Nat
  | [] => 0
  | b :: bs => (if b then 1 else 0) + successfulCodes bs

theorem successfulCodes_le (bs : List Bool) :
    successfulCodes bs ≤ bs.length := by
  induction bs with
  | nil => simp [successfulCodes]
  | cons b bs ih =>
    cases b <;> simp [successfulCodes] <;> omega

end Boundary

/-! Physical Representability Profile: independent finite counterexamples.
These statements do not prove the Python implementation or characterize
phenomenal experience. -/
namespace Representability

def observe (x : Bool × Bool) : Bool := x.1
def evolve (x : Bool × Bool) : Bool × Bool := (!x.1, x.2)
def predict (b : Bool) : Bool := !b

-- Exact predictive factorization on a declared observable.
theorem predictive_closure (x : Bool × Bool) :
    predict (observe x) = observe (evolve x) := rfl

-- The same observable is noninjective on the underlying states.
theorem predictive_not_representational :
    ∃ x y : Bool × Bool, x ≠ y ∧ observe x = observe y := by
  exact ⟨(false,false), (false,true), by decide, rfl⟩

-- No decoder of the perfectly predicted observable reconstructs both states.
theorem no_full_decoder (d : Bool → Bool × Bool)
    (h : ∀ x, d (observe x) = x) : False := by
  have h0 : d false = (false,false) := h (false,false)
  have h1 : d false = (false,true) := h (false,true)
  have hn : (false,false) ≠ (false,true) := by decide
  exact hn (h0.symm.trans h1)

-- A subsequent deterministic representation cannot recover an erased
-- distinction without additional inputs.
theorem alias_persists {A B C : Type} (f : A → B) (g : B → C)
    (x y : A) (h : f x = f y) : g (f x) = g (f y) :=
  congrArg g h

-- Undefined-at-first is distinct from collision and propagates.
theorem partial_undefined {A B C : Type} (f : A → Option B)
    (g : B → Option C) (x : A) (h : f x = none) :
    (f x).bind g = none := by
  simp [h]

-- Distinct reversible transformations with an order-sensitive commutator.
def a (x : Bool × Bool) : Bool × Bool := (!x.1,x.2)
def b (x : Bool × Bool) : Bool × Bool := (x.2,x.1)
def loop (x : Bool × Bool) : Bool × Bool := b (a (b (a x)))
def coarse (_ : Bool × Bool) : Bool := false

theorem masked_loop :
    loop (false,false) ≠ (false,false) ∧
    coarse (loop (false,false)) = coarse (false,false) := by
  decide

theorem energy_budget_excludes (cost budget : Nat) (h : budget < cost) :
    ¬ cost ≤ budget := by
  omega

end Representability
