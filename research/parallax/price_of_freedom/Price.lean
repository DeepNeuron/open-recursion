import Bridge

namespace Freedom

section Menu

variable {A S : Type} (legal goal : A → Prop) (loss : A → Nat) (see : A → S)
  (B e : Nat)

-- Net payoff is reward minus loss. Cross-add to avoid truncated subtraction.
def Wins (reward : A → Nat) : Prop :=
  ∃ x, legal x ∧ goal x ∧ ∀ y, legal y → ¬goal y →
    loss x + reward y + e < loss y + reward x

-- At any attained maximum, the witness formulation is equivalent to
-- requiring success for every choice within e of optimal payoff.
theorem near_best (reward : A → Nat) (best : A) (ok : legal best)
    (top : ∀ x, legal x → loss best + reward x ≤ loss x + reward best) :
    Wins legal goal loss e reward ↔
    ∀ y, legal y → loss y + reward best ≤ loss best + reward y + e → goal y := by
  constructor
  · rintro ⟨x, hx, _, beat⟩ y hy close
    apply Classical.byContradiction
    intro bad
    have := beat y hy bad
    have := top x hx
    omega
  · intro h
    refine ⟨best, ok, h best ok (by omega), ?_⟩
    intro y hy bad
    exact Nat.lt_of_not_ge (fun le => bad (h y hy le))

def Can : Prop :=
  ∃ pay : S → Nat, (∀ s, pay s ≤ B) ∧ Wins legal goal loss e (fun x => pay (see x))

-- Arbitrary deterministic contracts reduce to a prize on one label.
theorem evidence_iff :
    Can legal goal loss see B e ↔
    ∃ x, legal x ∧ goal x ∧ ∀ y, legal y → ¬goal y →
      loss x + e < loss y + B ∧ (see y = see x → loss x + e < loss y) := by
  classical
  constructor
  · rintro ⟨pay, cap, x, hx, go, beat⟩
    refine ⟨x, hx, go, ?_⟩
    intro y hy bad
    have h := beat y hy bad
    dsimp only at h
    have := cap (see x)
    constructor
    · omega
    · intro eq
      rw [eq] at h
      omega
  · rintro ⟨x, hx, go, test⟩
    refine ⟨fun s => if s = see x then B else 0, ?_, x, hx, go, ?_⟩
    · intro s
      dsimp only
      split <;> omega
    · intro y hy bad
      obtain ⟨bound, same⟩ := test y hy bad
      by_cases h : see y = see x
      · have := same h
        simp only [h, if_true]
        omega
      · simp only [h, ↓reduceIte]
        omega

end Menu

open Bridge

-- Independent recipient-periods before the deadline.
def area (x : Plan) : Nat → Nat
  | 0 => 0
  | t+1 => area x t + x t

def cost (H r k : Nat) (x : Plan) := r * area x H + k * x H
def late (n H c t : Nat) := n - c * (H - t)
def Done (n H : Nat) (x : Plan) := x H = n
def Prompt (n H c : Nat) (x : Plan) := ∀ t ≤ H, x t = early n c t
def finalCount (H : Nat) (x : Plan) := x H
def audit (H : Nat) (x : Plan) := (x H, area x H)

variable {n H c B r k e : Nat} {x y : Plan}

theorem accounting (h : Legal n H c x) (t : Nat) (ht : t ≤ H) :
    service n x t + area x t = n*t := by
  induction t with
  | zero => simp [service, area]
  | succ t ih =>
    have := ih (by omega)
    have := h.2.1 t (by omega)
    rw [service, area, Nat.mul_succ]
    omega

theorem late_legal (cap : n ≤ c*H) : Legal n H c (late n H c) := by
  refine ⟨by simp [late, Nat.sub_eq_zero_of_le cap], fun _ _ => Nat.sub_le .., ?_⟩
  intro t ht
  unfold late
  have eq : H-t = H-(t+1)+1 := by omega
  rw [eq, Nat.mul_succ]
  omega

theorem lower (h : Legal n H c x) (d : Done n H x) (t : Nat) (ht : t ≤ H) :
    late n H c t ≤ x t := by
  have bound : ∀ i, t ≤ i → i ≤ H → x i ≤ x t + c*(i-t) := by
    intro i
    induction i with
    | zero => intro lo _; have : t = 0 := by omega
              subst t
              simp
    | succ i ih =>
      intro lo hi
      by_cases eq : t = i+1
      · simp [eq]
      have := ih (by omega) (by omega)
      have := (h.2.2 i hi).2
      rw [show i+1-t = i-t+1 by omega, Nat.mul_succ]
      omega
  have := bound H ht (by omega)
  unfold Done at d
  unfold late
  omega

theorem upper (h : Legal n H c x) (t : Nat) (ht : t ≤ H) :
    x t ≤ early n c t := by
  have := envelope h t ht
  have := h.2.1 H (Nat.le_refl _)
  unfold early at *
  omega

theorem area_order (h : ∀ t ≤ H, x t ≤ y t) :
    area x H ≤ area y H ∧
    (area x H = area y H → ∀ t < H, x t = y t) := by
  induction H with
  | zero => simp [area]
  | succ H ih =>
    obtain ⟨le, eq⟩ := ih (fun t ht => h t (by omega))
    have := h H (by omega)
    rw [area, area]
    refine ⟨by omega, ?_⟩
    intro same t ht
    by_cases last : t = H
    · subst t; omega
    exact eq (by omega) t (by omega)

theorem cost_order (h : ∀ t ≤ H, x t ≤ y t) : cost H r k x ≤ cost H r k y :=
  Nat.add_le_add (Nat.mul_le_mul_left _ (area_order h).1)
    (Nat.mul_le_mul_left _ (h H (Nat.le_refl _)))

theorem cost_eq (h : Prompt n H c x) : cost H r k x = cost H r k (early n c) :=
  Nat.le_antisymm (cost_order fun t ht => Nat.le_of_eq (h t ht))
    (cost_order fun t ht => Nat.le_of_eq (h t ht).symm)

theorem idle (n H c r k : Nat) : Legal n H c (fun _ => 0) ∧
    cost H r k (fun _ => 0) = 0 := by
  have z : area (fun _ => 0) H = 0 := by
    induction H with
    | zero => rfl
    | succ H ih => simp [area, ih]
  simp [Legal, cost, z]

-- A zero-loss failure (idle) sets the floor. A verifiable least-loss
-- success attains it. The sponsor pays once, after observation.
theorem price_iff {S : Type} {signal : Plan → S} {goal : Plan → Prop}
    (pos : 0 < n) (finish : ∀ y, goal y → Done n H y)
    (ok : Legal n H c x) (go : goal x)
    (least : ∀ y, Legal n H c y → goal y → cost H r k x ≤ cost H r k y)
    (check : ∀ y, Legal n H c y → signal y = signal x → goal y) :
    Can (Legal n H c) goal (cost H r k) signal B e ↔ cost H r k x + e < B := by
  rw [evidence_iff]
  constructor
  · rintro ⟨z, hz, good, test⟩
    obtain ⟨hz₀, free⟩ := idle n H c r k
    have no : ¬goal (fun _ => 0) := by
      intro g
      have : 0 = n := finish _ g
      omega
    have b := (test _ hz₀ no).1
    have := least z hz good
    omega
  · intro b
    exact ⟨x, ok, go, fun y hy bad => ⟨by omega, fun eq => (bad (check y hy eq)).elim⟩⟩

def Fast (n H c : Nat) (x : Plan) := Done n H x ∧ Prompt n H c x

theorem enough (h : Legal n H c x) (d : Done n H x) : n ≤ c*H := by
  have := upper h H (Nat.le_refl _)
  unfold Done at d
  unfold early at *
  omega

theorem deadline_iff (pos : 0 < n) :
    Can (Legal n H c) (Done n H) (cost H r k) (finalCount H) B e ↔
    n ≤ c*H ∧ cost H r k (late n H c) + e < B := by
  by_cases cap : n ≤ c*H
  · have done : Done n H (late n H c) := by simp [Done, late]
    rw [and_iff_right cap]
    exact price_iff pos (fun _ g => g) (late_legal cap) done
      (fun _ hy gy => cost_order (lower hy gy))
      (fun _ _ eq => Eq.trans eq done)
  · rw [evidence_iff]
    exact iff_of_false (fun ⟨_, h, g, _⟩ => cap (enough h g)) (fun a => cap a.1)

theorem fast_iff (pos : 0 < n) :
    Can (Legal n H c) (Fast n H c) (cost H r k) (audit H) B e ↔
    n ≤ c*H ∧ cost H r k (early n c) + e < B := by
  by_cases cap : n ≤ c*H
  · have go : Fast n H c (early n c) := ⟨Nat.min_eq_left cap, fun _ _ => rfl⟩
    rw [and_iff_right cap]
    refine price_iff pos (fun _ g => g.1) (early_legal (Nat.le_refl _)) go
      (fun _ _ gy => Nat.le_of_eq (cost_eq gy.2).symm) ?_
    intro y hy eq
    obtain ⟨last, total⟩ := Prod.mk.inj eq
    refine ⟨last.trans go.1, ?_⟩
    intro t ht
    by_cases atEnd : t = H
    · subst t; exact last
    exact (area_order (upper hy)).2 total t (by omega)
  · rw [evidence_iff]
    exact iff_of_false (fun ⟨_, h, g, _⟩ => cap (enough h g.1)) (fun a => cap a.1)

-- Final count alone can enforce promptness only when every completed
-- schedule already coincides with the earliest one.
theorem terminal_iff (pos : 0 < n) :
    Can (Legal n H c) (Fast n H c) (cost H r k) (finalCount H) B e ↔
    n ≤ c*H ∧ Prompt n H c (late n H c) ∧ cost H r k (early n c) + e < B := by
  constructor
  · intro can
    obtain ⟨z, hz, gz, beat⟩ := (evidence_iff ..).mp can
    have cap := enough hz gz.1
    have hl := late_legal cap
    have dl : Done n H (late n H c) := by simp [Done, late]
    have same : Prompt n H c (late n H c) := by
      apply Classical.byContradiction
      intro bad
      have eq : finalCount H (late n H c) = finalCount H z := dl.trans gz.1.symm
      have := (beat _ hl (fun g => bad g.2)).2 eq
      have le : cost H r k (late n H c) ≤ cost H r k z := cost_order (lower hz gz.1)
      omega
    obtain ⟨h0, free⟩ := idle n H c r k
    have no : ¬Fast n H c (fun _ => 0) := by
      intro g
      have : 0 = n := g.1
      omega
    have b := (beat _ h0 no).1
    rw [cost_eq gz.2, free] at b
    exact ⟨cap, same, by omega⟩
  · rintro ⟨cap, same, b⟩
    have go : Fast n H c (early n c) := ⟨Nat.min_eq_left cap, fun _ _ => rfl⟩
    refine (price_iff pos (fun _ (g : Fast n H c _) => g.1)
      (early_legal (Nat.le_refl _)) go
      (fun _ _ gy => Nat.le_of_eq (cost_eq gy.2).symm) ?_).mpr b
    intro y hy eq
    have d : Done n H y := Eq.trans eq go.1
    refine ⟨d, fun t ht => Nat.le_antisymm (upper hy t ht) ?_⟩
    rw [← same t ht]
    exact lower hy d t ht

#print axioms near_best
#print axioms evidence_iff
#print axioms accounting
#print axioms deadline_iff
#print axioms fast_iff
#print axioms terminal_iff

end Freedom
