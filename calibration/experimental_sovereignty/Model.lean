import Std

/-! A write requests the target. A bad write can replace even a correct
state by a wrong one. A read can lie but never changes that state.
Budgets are global and may be coordinated. A receipt can be fixed to a
constant by the adversary, so the controller may as well ignore it. -/
namespace Sovereignty

inductive Plan where
  | stop
  | issue (next : Plan)
  | read (yes no : Plan)

def depth : Plan → Nat
  | .stop => 0
  | .issue p => depth p + 1
  | .read y n => max (depth y) (depth n) + 1

def writes : Plan → Nat
  | .stop => 0
  | .issue p => writes p + 1
  | .read y n => max (writes y) (writes n)

/-- Success is a physical postcondition at termination, including after
the last write. No premise that a command is delivered as requested. -/
def safe : Plan → Bool → Nat → Nat → Prop
  | .stop, state, _, _ => state = true
  | .issue p, _, d, r => safe p true d r ∧ (0 < d → safe p false (d-1) r)
  | .read y n, true, d, r => safe y true d r ∧ (0 < r → safe n true d (r-1))
  | .read y n, false, d, r => safe n false d r ∧ (0 < r → safe y false d (r-1))

def solves (p : Plan) (d r : Nat) := safe p false d r

theorem writes_needed (p : Plan) (d r : Nat) (ok : safe p false d r) :
    d+1 ≤ writes p := by
  induction p generalizing d with
  | stop => contradiction
  | issue p ih =>
    rw [safe] at ok
    rw [writes]
    cases d with
    | zero => omega
    | succ d => exact Nat.succ_le_succ (ih _ (ok.2 (by omega)))
  | read y n _ ih =>
    rw [safe] at ok
    rw [writes]
    have := ih d ok.1
    omega

theorem positive (p : Plan) (d r : Nat) (ok : safe p false d r) :
    1 ≤ depth p := by
  cases p with
  | stop => contradiction
  | _ => simp [depth]

end Sovereignty
