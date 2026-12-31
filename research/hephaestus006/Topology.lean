import Std
namespace Topology

-- At the optimal three-read cut, a live group contributes exactly one
-- output bit. The shift for a competing clean word is the XOR of all
-- three columns. Even the empty post-flip is a legal event.
def groups := [1,2,4]
def separates (p q r : Nat) :=
  (p ^^^ q ^^^ r) ∉ [0,p,q,r,p ^^^ q,p ^^^ r,q ^^^ r]

theorem rainbow : ∀ p ∈ groups, ∀ q ∈ groups, ∀ r ∈ groups,
    (separates p q r ↔ p ≠ q ∧ p ≠ r ∧ q ≠ r) ∧
    (separates p q r → p ^^^ q ^^^ r = 7 ∧ p + q + r = 7) := by
  unfold separates groups
  decide +kernel

def active (m : Nat) := if m = 0 then 0 else 1

-- Reverse accounting, starting with k terminal live wires. First contacts
-- keep three columns live by the 005 separation condition. For every other
-- operation only the control changes, from post column p to pre column b.
-- The Boolean records whether ALL ordinary gates retire a live control
-- for exactly one target charge.
inductive Trace (k : Nat) : Nat → Nat → Nat → Bool → Prop where
  | done : Trace k k 0 0 true
  | first {u n cost ok} (tail : Trace k u n cost ok) :
      Trace k u (n+1) (cost+2) ok
  | other {rest n cost ok p b fee} (paid : 1 ≤ fee)
      (tail : Trace k (rest + active p) n cost ok) :
      Trace k (rest + active b) n (cost + fee)
        (ok && decide (fee = 1 ∧ p = 0 ∧ b ≠ 0))

theorem tight {k u n cost ok} (h : Trace k u n cost ok) :
    u + 2*n ≤ k + cost ∧ (u + 2*n = k + cost → ok = true) := by
  induction h with
  | done => simp
  | first tail ih =>
    obtain ⟨bound, eq⟩ := ih
    exact ⟨by omega, fun _ => eq (by omega)⟩
  | @other rest n cost ok p b fee paid tail ih =>
    simp only [Bool.and_eq_true, decide_eq_true_eq, active] at ih ⊢
    obtain ⟨bound, eq⟩ := ih
    constructor
    · split at bound <;> split <;> omega
    · intro exactCost
      have strict : p = 0 ∧ b ≠ 0 ∧ fee = 1 := by
        split at bound <;> split at exactCost <;> omega
      obtain ⟨hp,hb,hf⟩ := strict
      simp only [if_pos hp, if_neg hb] at eq exactCost
      exact ⟨eq (by omega),hf,hp,hb⟩

theorem optimum {k cost reads ok} (h : Trace k 9 7 cost ok)
    (hk : 3 ≤ k) (hr : 2*k ≤ reads) (budget : 2 + cost + reads ≤ 28) :
    k = 3 ∧ reads = 6 ∧ cost = 20 ∧ ok = true := by
  obtain ⟨bound, eq⟩ := tight h
  exact ⟨by omega, by omega, by omega, eq (by omega)⟩

-- A CNOT with retired control copies the target's terminal column
-- backwards. It therefore stays in one group.
theorem fold {p q : Nat} (hp : p = 0) (hb : p ^^^ q ≠ 0) :
    q ≠ 0 ∧ p ^^^ q = q := by
  simp [hp] at hb ⊢
  exact hb

-- From a positively supported triple shift, the bad clean label is
-- reached even with a completely arbitrary classical decoder.
theorem tripleAlias {R : Type} (decode : Nat → R) (z p q r : Nat)
    (a : p ∈ groups) (b : q ∈ groups) (c : r ∈ groups) (h : separates p q r) :
    decode (z ^^^ (p ^^^ q ^^^ r)) = decode (z ^^^ 7) := by
  rw [((rainbow p a q b r c).2 h).1]

#print axioms rainbow
#print axioms tight
#print axioms optimum
#print axioms fold
#print axioms tripleAlias
end Topology
