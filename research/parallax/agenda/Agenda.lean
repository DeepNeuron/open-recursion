import Standards

/- Fix a candidate in the decision problem of PARALLAX VI. The input
   losses, permissions and complete roster are premises, not discoveries.
   H and D mark omissions. A protected item may never be omitted. -/
namespace Agenda
open Standards
variable {W A I : Type}

def Cover (blocked : W → Prop) (edge : W → A → Prop)
    (H : W → Prop) (D : A → Prop) :=
  (∀ w, blocked w → H w) ∧ (∀ w b, edge w b → H w ∨ D b)

def Pass (allowed : W → A → Prop) (loss : W → A → Loss I)
    (defeat : Loss I → Loss I → Prop) (a : A) (H : W → Prop) (D : A → Prop) :=
  ∀ w, ¬ H w → allowed w a ∧
    ∀ b, allowed w b ∧ ¬ D b → ¬ defeat (loss w b) (loss w a)

def against (allowed : W → A → Prop) (loss : W → A → Loss I)
    (defeat : Loss I → Loss I → Prop) (a : A) (w : W) (b : A) :=
  allowed w a ∧ allowed w b ∧ defeat (loss w b) (loss w a)

theorem pass_iff (allowed : W → A → Prop) (loss : W → A → Loss I)
    (defeat : Loss I → Loss I → Prop) (a : A) (H : W → Prop) (D : A → Prop) :
    Pass allowed loss defeat a H D ↔
      Cover (fun w => ¬ allowed w a) (against allowed loss defeat a) H D := by
  constructor
  · intro ok
    constructor
    · intro w ban
      exact Classical.byContradiction (fun vis => ban (ok w vis).1)
    · rintro w b ⟨_,perm,bad⟩
      by_cases h : H w
      · exact .inl h
      · exact .inr (Classical.byContradiction (fun d => (ok w h).2 b ⟨perm,d⟩ bad))
  · rintro ⟨blocked,covered⟩ w vis
    have perm : allowed w a := Classical.byContradiction (fun h => vis (blocked w h))
    exact ⟨perm, fun b hb bad => hb.2 ((covered w b ⟨perm,hb.1,bad⟩).resolve_left vis)⟩

theorem frontier_iff (allowed : W → A → Prop) (loss : W → A → Loss I)
    (a : A) (H : W → Prop) (D : A → Prop) (keep : ¬ D a) :
    (∀ w, ¬ H w → Front (fun b => allowed w b ∧ ¬ D b) (loss w) a) ↔
    Cover (fun w => ¬ allowed w a) (against allowed loss Better a) H D := by
  rw [← pass_iff]
  exact ⟨fun h w hw => ⟨(h w hw).1.1,(h w hw).2⟩,
         fun h w hw => ⟨⟨(h w hw).1,keep⟩,(h w hw).2⟩⟩

theorem optimal_iff (allowed : W → A → Prop) (loss : W → A → Loss I)
    (a : A) (H : W → Prop) (D : A → Prop) (keep : ¬ D a) :
    (∀ w, ¬ H w → Best (fun b => allowed w b ∧ ¬ D b) (loss w) a) ↔
    Cover (fun w => ¬ allowed w a)
      (against allowed loss (fun x y => ¬ Weak y x) a) H D := by
  rw [← pass_iff]
  constructor
  · exact fun h w hw => ⟨(h w hw).1.1, fun b hb bad => bad ((h w hw).2 b hb)⟩
  · exact fun h w hw => ⟨⟨(h w hw).1,keep⟩,
      fun b hb => Classical.byContradiction ((h w hw).2 b hb)⟩

noncomputable def cost {X : Type} (xs : List X) (p : X → Prop) : Nat := by
  classical
  exact xs.countP fun x => decide (p x)

theorem cost_mono {X : Type} (xs : List X) {p q : X → Prop}
    (sub : ∀ x, p x → q x) : cost xs p ≤ cost xs q := by
  classical
  unfold cost
  induction xs with
  | nil => simp
  | cons x xs ih =>
    by_cases h : p x
    · simp [List.countP_cons,h,sub x h,ih]
    · simp only [List.countP_cons,decide_eq_true_eq,h,if_false]; omega

def Need (edge : W → A → Prop) (H : W → Prop) (b : A) :=
  ∃ w, ¬ H w ∧ edge w b

def Valid {X : Type} (xs : List X) (lock : X → Prop) (p : Nat) (hide : X → Prop) :=
  cost xs hide ≤ p ∧ ∀ x, lock x → ¬ hide x

/-- For vertex counts the two lists enumerate their types without
    repetition. The logical equivalence also works with repeated costs.
    Require a retained world. Protect the focal action through lockA. -/
theorem budgets_iff (ws : List W) (acts : List A)
    (lockW blocked : W → Prop) (lockA : A → Prop) (edge : W → A → Prop)
    (p q : Nat) :
    (∃ H D, Valid ws lockW p H ∧ (∃ w, ¬ H w) ∧
        Valid acts lockA q D ∧ Cover blocked edge H D) ↔
    ∃ H, Valid ws lockW p H ∧ (∃ w, ¬ H w) ∧
        (∀ w, blocked w → H w) ∧ Valid acts lockA q (Need edge H) := by
  constructor
  · rintro ⟨H,D,hw,live,hd,h⟩
    have sub : ∀ b, Need edge H b → D b := by
      rintro b ⟨w,vis,e⟩
      exact (h.2 w b e).resolve_left vis
    exact ⟨H,hw,live,h.1,Nat.le_trans (cost_mono acts sub) hd.1,
      fun b pin need => hd.2 b pin (sub b need)⟩
  · rintro ⟨H,hw,live,hb,ha⟩
    refine ⟨H,Need edge H,hw,live,ha,hb,?_⟩
    intro w b e
    by_cases h : H w
    · exact .inl h
    · exact .inr ⟨w,h,e⟩

/-- An independently retained adverse cell or blocked row prevents
    a pass even without knowing any omission budgets. -/
theorem protected_rejection (blocked : W → Prop) (edge : W → A → Prop)
    (H : W → Prop) (D : A → Prop) :
    (¬ Cover blocked edge H D) ↔
    (∃ w, blocked w ∧ ¬ H w) ∨ (∃ w b, edge w b ∧ ¬ H w ∧ ¬ D b) := by
  classical
  constructor
  · intro fail
    apply Classical.byContradiction
    intro neither
    apply fail
    constructor
    · exact fun w bad => Classical.byContradiction (fun h => neither (.inl ⟨w,bad,h⟩))
    · intro w b e
      by_cases h : H w
      · exact .inl h
      · exact .inr (Classical.byContradiction (fun d => neither (.inr ⟨w,b,e,h,d⟩)))
  · rintro (⟨w,bad,vis⟩ | ⟨w,b,e,vis,showB⟩) cov
    · exact vis (cov.1 w bad)
    · exact showB ((cov.2 w b e).resolve_left vis)
end Agenda

#print axioms Agenda.pass_iff
#print axioms Agenda.frontier_iff
#print axioms Agenda.optimal_iff
#print axioms Agenda.cost_mono
#print axioms Agenda.budgets_iff
#print axioms Agenda.protected_rejection
