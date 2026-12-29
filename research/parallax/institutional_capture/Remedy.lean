import Capture

namespace Capture

-- A grant scheduled on q is usable before the day-q test, only if binding.
-- Every earlier test must already have passed. A booked later slot does
-- not retroactively cure an earlier failure.
def Protected (T b q grant : Nat) (binding : Bool) (d : Path) : Prop :=
  ∀ t ≤ T, d t ≤ (b : Int) + (if binding && decide (q ≤ t) then (grant : Int) else 0)

theorem advisory (T b q grant : Nat) (d : Path) :
    Protected T b q grant false d ↔ ¬ Fails T b d := by
  simp [Protected, Fails, Int.not_lt]

-- Exact timing and amount test, even for irregular paths.
theorem rescue_iff (T b q grant : Nat) (d : Path) :
    Protected T b q grant true d ↔
    (∀ t ≤ T, t < q → d t ≤ b) ∧ ¬ Fails T (b+grant) d := by
  constructor
  · intro p
    constructor
    · intro t ht hq
      have h := p t ht
      simpa [show ¬q ≤ t by omega] using h
    · rintro ⟨t, ht, high⟩
      have h := p t ht
      split at h <;> omega
  · rintro ⟨early, upper⟩ t ht
    simp only [Bool.true_and, decide_eq_true_eq]
    split
    · have h : d t ≤ ↑(b+grant) := by
        apply Int.not_lt.mp
        exact fun high => upper ⟨t, ht, high⟩
      omega
    · have := early t ht (by omega)
      omega

-- Certificate for the least permanent increase from the start.
theorem peak_iff (T b grant peak : Nat) (d : Path)
    (upper : ∀ t ≤ T, d t ≤ peak) (attained : ∃ t ≤ T, d t = peak) :
    ¬ Fails T (b+grant) d ↔ peak - b ≤ grant := by
  constructor
  · intro h
    obtain ⟨t, ht, he⟩ := attained
    have low : ¬ (↑(b+grant) : Int) < d t := fun high => h ⟨t, ht, high⟩
    omega
  · rintro enough ⟨t, ht, high⟩
    have := upper t ht
    omega

theorem extra_unit (b : Nat) (d : Path)
    (hd : d ∈ [wave (b+1), opposite (wave (b+1))]) :
    ¬ Fails (4*(b+1)) (b+1) d := by
  rintro ⟨t, ht, bad⟩
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hd
  rcases hd with rfl | rfl <;> simp only [opposite, wave] at bad
  all_goals repeat' first | omega | split at bad

#print axioms advisory
#print axioms rescue_iff
#print axioms peak_iff
#print axioms extra_unit
end Capture
