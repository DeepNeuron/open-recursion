import Fence

namespace Invisible.Quiet

/-- A one-period comparison under a stipulated common loss scale.
    The silent observation is the damage outcome, not the expenditure. -/
def damage (hazard renew : Bool) := hazard && !renew

def loss (hazard renew : Bool) : Nat :=
  if renew then 1 else if hazard then 3 else 0

theorem optimum (h : Bool) : loss h h < loss h (!h) := by cases h <;> decide

def worst (renew : Bool) := max (loss true renew) (loss false renew)

theorem minimax : worst true < worst false ∧ loss false false < loss false true := by
  decide

/-- Both fences were justified at founding. Only one hazard persists.
    The oldest mark additionally identifies the original hazard type.
    Newest outcomes come first. -/
def hazard (persists : Bool) (year : Nat) := persists || year == 0

def ledger (persists : Bool) : Nat → List Bool
  | 0 => [persists]
  | n+1 => damage (hazard persists n) true :: ledger persists n

theorem founding :
    hazard true 0 = true ∧ hazard false 0 = true ∧ ledger true 0 ≠ ledger false 0 := by
  decide

theorem overwrite (p : Bool) (n : Nat) :
    ledger p n = List.replicate n false ++ [p] := by
  induction n with
  | zero => rfl
  | succ n ih => simp [ledger, damage, ih, List.replicate_succ]

theorem erased (p : Bool) (k n : Nat) (old : k ≤ n) :
    (ledger p n).take k = List.replicate k false := by
  rw [overwrite, List.take_append_of_le_length (by simpa using old)]
  simp [Nat.min_eq_left old, Nat.min_eq_right old]

theorem fence (k n : Nat) (old : k ≤ n) (today : 0 < n)
    (review : Nat → List Bool → Bool) :
    ¬ ∀ p, review n ((ledger p n).take k) = hazard p n := by
  intro ok
  have t := ok true
  have f := ok false
  simp only [erased _ k n old] at t f
  cases n with
  | zero => omega
  | succ n => exact Bool.noConfusion (t.symm.trans f)

/-- Censoring and deletion are separate assumptions. Keeping the original
    mark suffices here under the assumed perfectly predictive founding type. -/
theorem preserved (p : Bool) (n : Nat) :
    (ledger p (n+1)).getLast? = some (hazard p (n+1)) := by
  simp [overwrite, hazard]

end Invisible.Quiet

namespace Invisible.Trap

open Fence Regime

/-- When both remaining regimes require renewal, today's verdict alone
    puts no constraint on the audit. Only one audit preserves tomorrow. -/
def next : Regime → Regime → Prop
  | c, y => y = c ∨ y = d
  | _, y => y = a ∨ y = b

def pair (x : Regime) := x = c ∨ x = d

def p : Model Regime Bool := ⟨pair, next, test, need⟩

theorem today (q : Bool) : separates p pair q := by
  rintro x y (rfl | rfl) (rfl | rfl) _ <;> rfl

theorem wrong_audit : ¬ horizon p 1 (post p pair true false) := by
  rintro ⟨q, sep, _⟩
  have bIn : post p pair true false b := ⟨d, .inr rfl, rfl, .inr rfl⟩
  have dIn : post p pair true false d := ⟨c, .inl rfl, rfl, .inr rfl⟩
  have bad := sep b d bIn dIn (by cases q <;> rfl)
  exact Bool.noConfusion bad

theorem right_audit (r : Bool) : horizon p 1 (post p pair false r) := by
  refine ⟨false, ?_, fun _ => trivial⟩
  rintro x y ⟨u, hu, eu, hx⟩ ⟨v, hv, ev, hy⟩ _
  rcases hu with rfl | rfl <;> rcases hv with rfl | rfl <;>
    rcases hx with rfl | rfl <;> rcases hy with rfl | rfl <;>
    first | rfl | exact Bool.noConfusion (eu.trans ev.symm)

end Invisible.Trap
