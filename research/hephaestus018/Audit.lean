import Evidence

namespace Precaution
open Action

/-! Exploratory follow-up. One transcript can represent one exposure
or six. Consider deterministic decisions. -/

/-- A report-only decision cannot attain the two separate optima. -/
theorem indistinguishable (a : Action) :
    ¬ (Covers 1 [a] 4 ∧ Covers 6 [a] 12) := by
  have lo := (deterministic 1 (by decide) a).1
  have hi := (deterministic 6 (by decide) a).1
  cases a <;> simp [pureBest, pureValue] at lo hi <;> simp [lo, hi]

/-- Extra regret relative to a count-aware deterministic decision.
This metric differs from worst regret relative to full hindsight. -/
def excessAtMost (a : Action) (extra : Nat) :=
  Covers 1 [a] (4 + extra) ∧ Covers 6 [a] (12 + extra)

theorem audit_gap (a : Action) :
    (excessAtMost a 5 ↔ a = sealed) ∧ ¬ excessAtMost a 4 := by
  simp only [excessAtMost, sharp 1 (by decide), sharp 6 (by decide), Endpoints]
  cases a <;> decide

/-- With the original criterion, even learning the count for free
cannot beat 12 in the worst case. Stopping already attains 12. -/
theorem audit_ceiling :
    (∀ a : Action, ∀ b, Covers 6 [a] b → 12 ≤ b) ∧
      Covers 1 [stop] 12 ∧ Covers 6 [stop] 12 := by
  refine ⟨fun a => (deterministic 6 (by decide) a).2, ?_, ?_⟩
  · rw [sharp 1 (by decide)]; unfold Endpoints; decide
  · rw [sharp 6 (by decide)]; unfold Endpoints; decide

/-- With state chosen after the ticket is observed, the adversary can
demand each ticket's own endpoint. Its expected demand cannot beat
the best deterministic value on the decision maker's behalf. -/
def visible (n : Nat) (a : Action) :=
  max (fee a) (fee a + n * cap a - oracle n)

theorem visible_exact (n : Nat) (hn : 1 ≤ n) (a : Action) (b : Nat) :
    Covers n [a] b ↔ visible n a ≤ b := by
  rw [sharp n hn]
  simp only [Endpoints, fees, caps, List.map_cons, List.map_nil, List.sum_cons,
    List.sum_nil, List.length_singleton, Nat.add_zero, Nat.one_mul, visible]
  omega

theorem visible_floor (n : Nat) (hn : 1 ≤ n) (p : Plan) :
    p.length * pureValue n ≤ (p.map (visible n)).sum := by
  induction p with
  | nil => simp
  | cons a p ih =>
    have h := (deterministic n hn a).2 (visible n a)
      ((visible_exact n hn a _).mpr (Nat.le_refl _))
    simp only [List.length_cons, List.map_cons, List.sum_cons, Nat.succ_mul]
    omega

#print axioms indistinguishable
#print axioms audit_gap
#print axioms audit_ceiling
#print axioms visible_exact
#print axioms visible_floor
end Precaution
