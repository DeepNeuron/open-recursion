import Std

namespace Bridge

-- x t is usable portable capacity after t completed periods.
abbrev Plan := Nat → Nat

def Legal (n H c : Nat) (x : Plan) : Prop :=
  x 0 = 0 ∧ (∀ t ≤ H, x t ≤ n) ∧
  ∀ t < H, x t ≤ x (t+1) ∧ x (t+1) ≤ x t + c

-- Actual charges. Service in period t+1 uses capacity present at t.
def spend (n p : Nat) (x : Plan) : Nat → Nat
  | 0 => 0
  | t+1 => spend n p x t + (n - x t) + p * (x (t+1) - x t)

def service (n : Nat) (x : Plan) : Nat → Nat
  | 0 => 0
  | t+1 => service n x t + (n - x t)

def early (q c t : Nat) := min q (c*t)

def minimum (n H c p q : Nat) := service n (early q c) H + p*q

-- All charges must be covered as incurred. No future replenishment assumed.
def Funded (n H p stock : Nat) (x : Plan) : Prop :=
  ∀ t ≤ H, spend n p x t ≤ stock

def Handoff (n H c p s stock q : Nat) : Prop :=
  ∃ x : Plan, Legal n H c x ∧ x H = q ∧ Funded n H p stock x ∧ n ≤ x H + s

variable {n H c p q stock : Nat} {x : Plan}

theorem stock_test : Funded n H p stock x ↔ spend n p x H ≤ stock := by
  constructor
  · exact fun h => h H (Nat.le_refl H)
  · intro h t ht
    suffices spend n p x t ≤ spend n p x H by omega
    clear h
    induction H with
    | zero => have : t = 0 := by omega
              subst t
              exact Nat.le_refl _
    | succ H ih =>
      by_cases e : t = H+1
      · rw [e]; exact Nat.le_refl _
      · have := ih (by omega)
        simp only [spend]
        omega

theorem accounting (h : Legal n H c x) (t : Nat) (ht : t ≤ H) :
    spend n p x t = service n x t + p * x t := by
  induction t with
  | zero => simp [spend, service, h.1]
  | succ t ih =>
    have inc := (h.2.2 t ht).1
    have paid := Nat.mul_le_mul_left p inc
    rw [spend, service, ih (by omega), Nat.mul_sub]
    omega

theorem envelope (h : Legal n H c x) (t : Nat) (ht : t ≤ H) :
    x t ≤ early (x H) c t := by
  have capacity : x t ≤ c*t := by
    induction t with
    | zero => simp [h.1]
    | succ t ih =>
      have step := (h.2.2 t ht).2
      rw [Nat.mul_succ]
      have := ih (by omega)
      omega
  have monotone : ∀ u, t ≤ u → u ≤ H → x t ≤ x u := by
    intro u
    induction u with
    | zero => intro e _; have : t = 0 := by omega
              subst t
              exact Nat.le_refl _
    | succ u ih =>
      intro lo hi
      by_cases e : t = u+1
      · rw [e]; exact Nat.le_refl _
      · have := ih (by omega) (by omega)
        have step := (h.2.2 u hi).1
        omega
  exact Nat.le_min.mpr ⟨monotone H ht (Nat.le_refl _), capacity⟩

theorem cheapest (h : Legal n H c x) :
    minimum n H c p (x H) ≤ spend n p x H := by
  have aux : ∀ t ≤ H, service n (early (x H) c) t ≤ service n x t := by
    intro t
    induction t with
    | zero => intro _; exact Nat.le_refl _
    | succ t ih =>
      intro ht
      have prev := ih (by omega)
      have d := envelope h t (by omega)
      rw [service, service]
      omega
  rw [accounting h H (Nat.le_refl _)]
  exact Nat.add_le_add_right (aux H (Nat.le_refl _)) _

theorem early_legal (bound : q ≤ n) : Legal n H c (early q c) := by
  refine ⟨by simp [early], ?_, ?_⟩
  · intro t _; unfold early; omega
  · intro t _; unfold early; rw [Nat.mul_succ]; omega

theorem feasible_iff (n H c p s stock q : Nat) :
    Handoff n H c p s stock q ↔
      q ≤ n ∧ q ≤ c*H ∧ n ≤ q+s ∧ minimum n H c p q ≤ stock := by
  constructor
  · rintro ⟨x, h, rfl, funded, enough⟩
    have cap := envelope h H (Nat.le_refl _)
    unfold early at cap
    exact ⟨h.2.1 H (Nat.le_refl _), by omega, enough,
      Nat.le_trans (cheapest h) (stock_test.mp funded)⟩
  · rintro ⟨pop, cap, enough, cost⟩
    have eq : early q c H = q := Nat.min_eq_left cap
    have ok : Legal n H c (early q c) := early_legal pop
    refine ⟨early q c, ok, eq, stock_test.mpr ?_, by omega⟩
    rw [accounting ok H (Nat.le_refl _), eq]
    exact cost

-- Three periods of identical service for identical total spending.
theorem matched :
    spend 3 1 (early 0 1) 3 = 9 ∧ spend 3 1 (early 3 1) 3 = 9 ∧
    Handoff 3 3 1 1 0 9 3 ∧ ¬ Handoff 3 3 1 1 0 9 0 := by
  simp only [feasible_iff]
  decide

theorem additional_seats_save :
    Handoff 3 5 1 1 2 9 3 ∧ ¬ Handoff 3 5 1 1 2 9 1 ∧
    minimum 3 5 1 1 1 = 12 ∧ minimum 3 5 1 1 3 = 9 := by
  simp only [feasible_iff]
  decide

#print axioms stock_test
#print axioms accounting
#print axioms cheapest
#print axioms feasible_iff
#print axioms matched
#print axioms additional_seats_save
end Bridge
