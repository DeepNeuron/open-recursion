import Std

/- Finite, uniform draw from a fixed list of equally likely outcomes.
   Repetitions count separately. Nothing inside this model verifies the
   sampling mechanism or completeness of an external roster. -/
namespace FixedDraw

variable {A : Type}

def tail (draws : List A) (score : A → Nat) (x : Nat) : Nat :=
  draws.countP fun a => decide (score a ≤ x)

private theorem subset (xs : List A) (p q : A → Bool)
    (h : ∀ a ∈ xs, p a → q a) : xs.countP p ≤ xs.countP q := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    have hi := ih (fun a ha => h a (by simp [ha]))
    have hx := h x (by simp)
    cases hp : p x <;> cases hq : q x <;>
      simp [List.countP_cons, hp, hq] at hx ⊢ <;> omega

theorem tail_mono (draws : List A) (score : A → Nat) (x y : Nat) (le : x ≤ y) :
    tail draws score x ≤ tail draws score y :=
  subset draws _ _ (fun _ _ b => decide_eq_true (Nat.le_trans (of_decide_eq_true b) le))

private theorem greatest (xs : List A) (f : A → Nat) (h : xs ≠ []) :
    ∃ a ∈ xs, ∀ b ∈ xs, f b ≤ f a := by
  induction xs with
  | nil => contradiction
  | cons x xs ih =>
    by_cases empty : xs = []
    · subst xs
      exact ⟨x, by simp, by simp⟩
    obtain ⟨y,hy,he⟩ := ih empty
    by_cases le : f x ≤ f y
    · refine ⟨y, by simp [hy], ?_⟩
      intro b hb
      rcases List.mem_cons.mp hb with rfl | hb
      · exact le
      · exact he b hb
    · refine ⟨x, by simp, ?_⟩
      intro b hb
      rcases List.mem_cons.mp hb with rfl | hb
      · exact Nat.le_refl _
      · exact Nat.le_trans (he b hb) (by omega)

/-- If every failure lies in a sufficiently small inclusive lower tail,
    all failures together lie in one such tail. This also handles ties. -/
theorem rank_bound (draws : List A) (score : A → Nat) (bad : A → Bool)
    (p q : Nat) (rare : ∀ a ∈ draws, bad a →
      q * tail draws score (score a) ≤ p * draws.length) :
    q * draws.countP bad ≤ p * draws.length := by
  by_cases empty : draws.filter bad = []
  · rw [List.countP_eq_zero.mpr (List.filter_eq_nil_iff.mp empty)]
    simp
  obtain ⟨a,ha,top⟩ := greatest _ score empty
  obtain ⟨mem,fail⟩ := List.mem_filter.mp ha
  apply Nat.le_trans _ (rare a mem fail)
  apply Nat.mul_le_mul_left
  exact subset draws bad _ (fun b hb h => decide_eq_true (top b (List.mem_filter.mpr ⟨hb,h⟩)))

/-- Highest retained population count up to n. Zero is the fallback. -/
def cap (accept : Nat → Bool) : Nat → Nat
  | 0 => 0
  | n + 1 => if accept (n+1) then n+1 else cap accept n

theorem retained_le (accept : Nat → Bool) (n k : Nat)
    (hk : k ≤ n) (ha : accept k) : k ≤ cap accept n := by
  induction n with
  | zero => exact hk
  | succ n ih =>
    rw [cap]
    split
    · exact hk
    · rename_i hn
      apply ih
      apply Classical.byContradiction
      intro h
      have : k = n+1 := by omega
      exact hn (this ▸ ha)

def upper (draws : List A) (score : Nat → A → Nat) (n p q x : Nat) : Nat :=
  cap (fun k => decide (p * draws.length < q * tail draws (score k) x)) n

/-- For alpha = p/q, undercoverage is at most alpha, by counting.
    At the true K the score distribution MUST be the actual fixed design.
    The observation may have adversarial errors, provided x upper-bounds
    its true sampled count on every draw. Other candidates need no nesting. -/
theorem coverage (draws : List A) (score : Nat → A → Nat)
    (n k p q : Nat) (hk : k ≤ n) (x : A → Nat)
    (honest : ∀ a ∈ draws, score k a ≤ x a) :
    q * draws.countP (fun a => decide (upper draws score n p q (x a) < k))
      ≤ p * draws.length := by
  apply rank_bound draws (score k)
  intro a mem fail
  have h := of_decide_eq_true fail
  apply Nat.le_trans (Nat.mul_le_mul_left q (show
    tail draws (score k) (score k a) ≤ tail draws (score k) (x a) from
    tail_mono draws (score k) _ _ (honest a mem)))
  apply Nat.le_of_not_gt
  intro big
  exact Nat.not_lt_of_ge (retained_le _ n k hk (decide_eq_true big)) h

/-- Underreporting by at most c flags suffices, even when errors
    are chosen after seeing the sample. -/
theorem robust (draws : List A) (score : Nat → A → Nat) (n k m c p q : Nat)
    (hk : k ≤ n) (reported : A → Nat)
    (bounded : ∀ a ∈ draws, score k a ≤ m ∧ score k a ≤ reported a + c) :
    q * draws.countP (fun a => decide
      (upper draws score n p q (min m (reported a + c)) < k)) ≤ p * draws.length :=
  coverage draws score n k p q hk _ (fun a ha => Nat.le_min.mpr (bounded a ha))

/-- Two possible positions. Sample one. For any fixed single change,
    there is a 1/2 chance of seeing zero. If the change can follow the
    draw to the other position, every draw sees zero. -/
def score2 (k : Nat) (i : Bool) := if k = 0 then 0 else if k = 1 then i.toNat else 1

theorem selection_failure :
    let draws := [false,true]
    let limit := upper draws score2 2 1 2
    draws.countP (fun i => decide (limit (score2 1 i) < 1)) = 1 ∧
    draws.countP (fun i => decide (limit (i == !i).toNat < 1)) = 2 := by decide

end FixedDraw

#print axioms FixedDraw.rank_bound
#print axioms FixedDraw.retained_le
#print axioms FixedDraw.coverage
#print axioms FixedDraw.robust
#print axioms FixedDraw.selection_failure
