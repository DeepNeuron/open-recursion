import Mathlib.Dynamics.PeriodicPts.Lemmas

namespace Butterfly
open Function

/-- A missing red edge is encoded as a fixed point. The rotation R ∘ B
reaches a different fixed point within half a period. -/
theorem walk {S : Type} [Fintype S] (R B : S → S)
    (r : Involutive R) (b : Involutive B) (free : ∀ x, B x ≠ x)
    (s : S) (start : R s = s) :
    ∃ k : ℕ, 0 < k ∧ 2*k ≤ Fintype.card S ∧
      R ((R ∘ B)^[k] s) = (R ∘ B)^[k] s ∧ (R ∘ B)^[k] s ≠ s := by
  let f := R ∘ B
  let p := minimalPeriod f s
  have hp : 0 < p := minimalPeriod_pos_of_mem_periodicPts
    ((r.injective.comp b.injective).mem_periodicPts s)
  have cap : p ≤ Fintype.card S := minimalPeriod_le_card
  have rev (i j : ℕ) (h : i + j = p) : R (f^[i] s) = f^[j] s := by
    induction i generalizing j with
    | zero =>
      have hj : j = p := by omega
      subst j
      exact start.trans (show f^[p] s = s from isPeriodicPt_minimalPeriod f s).symm
    | succ i ih =>
      have hi := ih (j+1) (by omega)
      rw [iterate_succ_apply'] at hi ⊢
      change R (R (B _)) = _
      change R _ = R (B _) at hi
      rw [r, r.injective hi, b]
  let k := p / 2
  have ev : k + k = p := by
    by_contra h
    have he := rev (k+1) k (by dsimp [k] at *; omega)
    rw [iterate_succ_apply'] at he
    change R (R (B _)) = _ at he
    rw [r] at he
    exact free _ he
  refine ⟨k, by omega, by omega, rev k k ev, ?_⟩
  intro he
  have short : p ≤ k := IsPeriodicPt.minimalPeriod_le (by omega : 0 < k)
    (show IsPeriodicPt f k s from he)
  omega

#print axioms walk
end Butterfly
