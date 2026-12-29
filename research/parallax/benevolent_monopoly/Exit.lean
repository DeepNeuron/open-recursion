import Bridge

namespace Bridge

-- q is fixed before the failure scenario is revealed. Fallback seats are
-- fungible, separately funded and guaranteed to activate at handoff.
def Robust {W : Type} (n H c p stock q : Nat) (seats : W → Nat) : Prop :=
  ∃ x : Plan, Legal n H c x ∧ x H = q ∧ Funded n H p stock x ∧
    ∀ w, n ≤ x H + seats w

theorem worst_case {W : Type} (n H c p stock q : Nat) (seats : W → Nat)
    (worst : W) (low : ∀ w, seats worst ≤ seats w) :
    Robust n H c p stock q seats ↔ Handoff n H c p (seats worst) stock q := by
  constructor
  · rintro ⟨x, h, e, money, ok⟩
    exact ⟨x, h, e, money, ok worst⟩
  · rintro ⟨x, h, e, money, ok⟩
    exact ⟨x, h, e, money, fun w => Nat.le_trans ok (Nat.add_le_add_left (low w) _)⟩

-- A single fallback place is a valid individual answer for any number
-- of isolated applicants, but cannot serve any group of size ≥ 2.
theorem isolated (n : Nat) (hn : 2 ≤ n) :
    (∀ _ : Fin n, Handoff 1 1 0 0 1 1 0) ∧ ¬ Handoff n 1 0 0 1 n 0 := by
  simp only [feasible_iff]
  constructor
  · intro _; decide
  · omega

-- Service delivered over the previous H days neither increases stock
-- nor implies any fallback. Vary the fallback after identical service.
theorem exit_unidentified (n H : Nat) (hn : 0 < n) :
    Handoff n H 0 0 n (minimum n H 0 0 0) 0 ∧
    ¬ Handoff n H 0 0 0 (minimum n H 0 0 0) 0 := by
  simp only [feasible_iff]
  omega

theorem no_early_exit {n H c p s stock q : Nat} (h : n > c*H + s) :
    ¬ Handoff n H c p s stock q := by
  rw [feasible_iff]
  omega

-- A common controller can cancel both substitutes at once.
theorem shared_controller :
    Robust 2 1 0 1 2 0 (fun _ : Bool => 2) ∧
    ¬ Robust 2 1 0 1 2 0 (fun lost : Bool => if lost then 0 else 2) := by
  constructor
  · rw [worst_case _ _ _ _ _ _ _ true (by intro w; omega), feasible_iff]
    decide
  · rw [worst_case _ _ _ _ _ _ _ true (by intro w; cases w <;> decide), feasible_iff]
    decide

#print axioms worst_case
#print axioms isolated
#print axioms exit_unidentified
#print axioms no_early_exit
#print axioms shared_controller
end Bridge
