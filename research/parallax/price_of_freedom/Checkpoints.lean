import Price

namespace Freedom
open Bridge

-- Additional mathematical corollary. No change to the registered grid.
-- Sample only the aggregate counts on either side of the last setup.
def samples (u : Nat) (x : Plan) := (x u, x (u+1))

theorem two_counts {n H c u : Nat} {x : Plan} (ok : Legal n H c x)
    (before : c*u ≤ n) (after : n ≤ c*(u+1)) (time : u+1 ≤ H) :
    samples u x = (c*u, n) ↔ Fast n H c x := by
  constructor
  · intro seen
    obtain ⟨full, done⟩ := Prod.mk.inj seen
    have suffix : ∀ i, u+1 ≤ i → i ≤ H → x i = n := by
      intro i
      induction i with
      | zero => omega
      | succ i ih =>
        intro lo hi
        by_cases eq : i = u
        · subst i; exact done
        have := ih (by omega) (by omega)
        have := (ok.2.2 i hi).1
        have := ok.2.1 (i+1) hi
        omega
    refine ⟨suffix H time (Nat.le_refl _), ?_⟩
    intro t ht
    by_cases pre : t ≤ u
    · have sat : Legal (c*u) u c x := by
        refine ⟨ok.1, ?_, fun i hi => ok.2.2 i (by omega)⟩
        intro i hi
        have bound := upper ok i (by omega)
        have := Nat.mul_le_mul_left c hi
        unfold early at bound
        omega
      have lo := lower sat full t pre
      have hi := upper ok t ht
      have := Nat.mul_le_mul_left c pre
      unfold late at lo
      rw [Nat.mul_sub] at lo
      unfold early at *
      omega
    · have := Nat.mul_le_mul_left c (show u+1 ≤ t by omega)
      rw [suffix t (by omega) ht, early, Nat.min_eq_left (by omega)]
  · intro h
    unfold samples
    rw [h.2 u (by omega), h.2 (u+1) time, early, early,
        Nat.min_eq_right before, Nat.min_eq_left after]

theorem sample_price {n H c u r k e B : Nat} (pos : 0 < n)
    (before : c*u ≤ n) (after : n ≤ c*(u+1)) (time : u+1 ≤ H) :
    Can (Legal n H c) (Fast n H c) (cost H r k) (samples u) B e ↔
      cost H r k (early n c) + e < B := by
  have cap := Nat.le_trans after (Nat.mul_le_mul_left c time)
  have go : Fast n H c (early n c) := ⟨Nat.min_eq_left cap, fun _ _ => rfl⟩
  have legal : Legal n H c (early n c) := early_legal (Nat.le_refl _)
  refine price_iff pos (fun _ g => g.1) legal go
    (fun _ _ gy => Nat.le_of_eq (cost_eq gy.2).symm) ?_
  intro y hy eq
  exact (two_counts hy before after time).mp
    (eq.trans ((two_counts legal before after time).mpr go))


-- One fixed sample can be insufficient, even if it is selected optimally.
-- The prompt path is (0,2,3,3). Each rival differs at only one time.
def slowStart (t : Nat) := if t = 1 then 1 else early 3 2 t
def slowFinish (t : Nat) := if t = 2 then 2 else early 3 2 t

theorem single_fails (t B e r k : Nat) (ht : t ≤ 3) :
    ¬Can (Legal 3 3 2) (Fast 3 3 2) (cost 3 r k) (fun x => x t) B e := by
  have rival : ∃ y, Legal 3 3 2 y ∧ ¬Fast 3 3 2 y ∧ y t = early 3 2 t := by
    by_cases one : t = 1
    · refine ⟨slowFinish, ?_, fun g => ?_, by subst t; rfl⟩
      · unfold Legal slowFinish early
        refine ⟨rfl, fun i hi => ?_, fun i hi => ?_⟩ <;> repeat' first | omega | split
      · have : 2 = 3 := g.2 2 (by decide)
        contradiction
    · refine ⟨slowStart, ?_, fun g => ?_, by simp [slowStart, one]⟩
      · unfold Legal slowStart early
        refine ⟨rfl, fun i hi => ?_, fun i hi => ?_⟩ <;> repeat' first | omega | split
      · have : 1 = 2 := g.2 1 (by decide)
        contradiction
  obtain ⟨y, hy, bad, matchAt⟩ := rival
  intro can
  obtain ⟨x, _, good, beat⟩ := (evidence_iff ..).mp can
  have := (beat y hy bad).2 (matchAt.trans (good.2 t ht).symm)
  have le : cost 3 r k y ≤ cost 3 r k x :=
    cost_order fun i hi => by rw [good.2 i hi]; exact upper hy i hi
  omega

#print axioms two_counts
#print axioms sample_price
#print axioms single_fails
end Freedom
