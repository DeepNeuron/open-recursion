import Init

namespace Sufficient

/-- A stop at a reproducible history must return a single acceptable answer. -/
def Certified {W A : Type} (compatible : W → Prop) (ok : W → A → Prop) :=
  ∃ a, ∀ w, compatible w → ok w a

theorem refinement {W A : Type} {c d : W → Prop} {ok : W → A → Prop}
    (h : Certified c ok) (sub : ∀ w, d w → c w) : Certified d ok := by
  obtain ⟨a, ha⟩ := h
  exact ⟨a, fun w hw => ha w (sub w hw)⟩

theorem pairwise_fails :
    (∀ x y : Fin 3, ∃ a : Fin 3, a ≠ x ∧ a ≠ y) ∧
    ¬ Certified (fun _ : Fin 3 => True) (fun w a => a ≠ w) := by
  constructor
  · intro x y
    by_cases h0 : x ≠ 0 ∧ y ≠ 0
    · exact ⟨0, Ne.symm h0.1, Ne.symm h0.2⟩
    by_cases h1 : x ≠ 1 ∧ y ≠ 1
    · exact ⟨1, Ne.symm h1.1, Ne.symm h1.2⟩
    exact ⟨2, by omega, by omega⟩
  · rintro ⟨a, h⟩
    exact h a trivial rfl

/-- A completion is a list of radial positions of individual hidden units.
    C and B are residual budgets after the visible prefix. -/
def Possible (r C B n : Nat) : Prop :=
  ∃ xs : List Nat, xs.length = n ∧ n ≤ C ∧ xs.sum ≤ B ∧ ∀ x ∈ xs, r < x

def width (r C B : Nat) := min C (B / (r + 1))

theorem tail_cost (xs : List Nat) (r : Nat) (h : ∀ x ∈ xs, r < x) :
    xs.length * (r + 1) ≤ xs.sum := by
  induction xs with
  | nil => simp
  | cons a xs ih =>
    have ha := h a (by simp)
    have hb := ih (fun x hx => h x (by simp [hx]))
    simp only [List.length_cons, List.sum_cons, Nat.succ_mul]
    omega

theorem packed (n d : Nat) : (List.replicate n d).sum = n * d := by
  induction n with
  | zero => simp
  | succ n ih => simp [List.replicate_succ, ih, Nat.succ_mul, Nat.add_comm]

theorem exact_tail (r C B n : Nat) : Possible r C B n ↔ n ≤ width r C B := by
  unfold width
  rw [Nat.le_min, Nat.le_div_iff_mul_le (by omega : 0 < r + 1)]
  constructor
  · rintro ⟨xs, rfl, cap, cost, hidden⟩
    exact ⟨cap, Nat.le_trans (tail_cost xs r hidden) cost⟩
  · rintro ⟨cap, cost⟩
    refine ⟨List.replicate n (r+1), by simp, cap, by rwa [packed], ?_⟩
    intro x hx
    have := (List.mem_replicate.mp hx).2
    omega

def Close (e s a : Nat) := s ≤ a + e ∧ a ≤ s + e

theorem estimate_iff (r C B seen e : Nat) :
    Certified (Possible r C B) (fun n a => Close e (seen+n) a) ↔
    width r C B ≤ 2*e := by
  constructor
  · rintro ⟨a, h⟩
    have low := (h 0 ((exact_tail ..).mpr (Nat.zero_le _))).2
    have high := (h _ ((exact_tail r C B (width r C B)).mpr (Nat.le_refl _))).1
    omega
  · intro hw
    refine ⟨seen + width r C B / 2, ?_⟩
    intro n hn
    have := (exact_tail ..).mp hn
    unfold Close
    omega

theorem threshold_iff (r C B seen t : Nat) :
    Certified (Possible r C B)
      (fun n (a : Bool) => (a = true ↔ t ≤ seen + n)) ↔
    t ≤ seen ∨ seen + width r C B < t := by
  constructor
  · rintro ⟨a, h⟩
    have low := h 0 ((exact_tail ..).mpr (Nat.zero_le _))
    have high := h _ ((exact_tail r C B (width r C B)).mpr (Nat.le_refl _))
    by_cases ha : a = true
    · exact .inl (by simpa using low.mp ha)
    · exact .inr (Nat.lt_of_not_ge (fun ht => ha (high.mpr ht)))
  · rintro (ht | ht)
    · exact ⟨true, fun n _ => iff_of_true rfl (by omega)⟩
    · refine ⟨false, fun n hn => ?_⟩
      have := (exact_tail ..).mp hn
      simp [show ¬ t ≤ seen + n by omega]

/-- All residual budgets are covered, and the empty prefix realizes both maxima. -/
theorem worst_radius (r C B e : Nat) :
    (∀ c ≤ C, ∀ b ≤ B, ∀ seen,
      Certified (Possible r c b) (fun n a => Close e (seen+n) a)) ↔
    C ≤ 2*e ∨ B / (2*e+1) ≤ r := by
  have edge (b : Nat) : b / (r+1) ≤ 2*e ↔ b / (2*e+1) ≤ r := by
    rw [← Nat.lt_succ_iff, Nat.div_lt_iff_lt_mul (by omega : 0 < r+1),
        ← Nat.lt_succ_iff, Nat.div_lt_iff_lt_mul (by omega : 0 < 2*e+1), Nat.mul_comm]
  simp only [estimate_iff, width]
  constructor
  · intro h
    have := h C (by omega) B (by omega) 0
    rw [← edge]
    omega
  · intro h c hc b hb _
    have := edge b
    have le : b / (2*e+1) ≤ B / (2*e+1) :=
      (Nat.le_div_iff_mul_le (by omega)).mpr
        (Nat.le_trans (Nat.div_mul_le_self _ _) hb)
    omega

/-- Even an adaptive next radius cannot distinguish a quiet world from a
    delayed jump if it commits after finitely many all-zero replies. -/
inductive Plan where
  | answer (a : Nat)
  | ask (r : Nat) (next : Nat → Plan)

def Plan.run : Plan → (Nat → Nat) → Nat
  | .answer a, _ => a
  | .ask r next, f => (next (f r)).run f

def delay (d m i : Nat) := if i ≤ d then 0 else m

theorem finite_transcript (p : Plan) :
    ∃ R, ∀ d ≥ R, ∀ m, p.run (delay d m) = p.run (fun _ => 0) := by
  induction p with
  | answer a => exact ⟨0, fun _ _ _ => rfl⟩
  | ask r next ih =>
    obtain ⟨R, h⟩ := ih 0
    refine ⟨max r R, fun d hd m => ?_⟩
    have hz : delay d m r = 0 := if_pos (by omega)
    simp only [Plan.run, hz]
    exact h d (by omega) m

theorem no_unrestricted_stop (p : Plan) (e : Nat) :
    ¬ (Close e 0 (p.run (fun _ => 0)) ∧
        ∀ d m, Close e m (p.run (delay d m))) := by
  rintro ⟨h, hall⟩
  obtain ⟨R, quiet⟩ := finite_transcript p
  have clash := (hall R (2*e+1)).1
  rw [quiet R (by omega)] at clash
  unfold Close at h
  omega

#print axioms refinement
#print axioms pairwise_fails
#print axioms tail_cost
#print axioms packed
#print axioms exact_tail
#print axioms estimate_iff
#print axioms threshold_iff
#print axioms worst_radius
#print axioms finite_transcript
#print axioms no_unrestricted_stop

end Sufficient
