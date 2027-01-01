import Std

namespace Observed

variable {P R M A B Q : Type}

/-- P is the old priority, M the policy after the first attempt.
    Even the whole post-attempt policy is disclosed. -/
def evidence (log : P → R) (w : P × M) := (log w.1, w.2)

def possible (log : P → R) (goal : P → A) (p : P) (a : A) : Prop :=
  ∃ q, log q = log p ∧ goal q = a

/-- With unrestricted switching and continuity on the never-inspected
    branch, post-attempt information removes no old candidate. -/
theorem sharp (log : P → R) (goal : P → A) (p : P) (m : M) (a : A) :
    (∃ w : P × M, evidence log w = evidence log (p,m) ∧ goal w.1 = a) ↔
      possible log goal p a := by
  constructor
  · rintro ⟨w,eq,h⟩
    exact ⟨w.1,congrArg Prod.fst eq,h⟩
  · rintro ⟨q,eq,h⟩
    exact ⟨(q,m),Prod.ext eq rfl,h⟩

-- Each next question can depend on the archive and every previous reply.
-- A "monitor off" request is just another question after the switch.
def replies (log : P → R) (ask : R → List B → Q)
    (answer : M → List B → Q → B) (w : P × M) : Nat → List B
  | 0 => []
  | n+1 =>
    let prev := replies log ask answer w n
    answer w.2 prev (ask (log w.1) prev) :: prev

theorem indistinguishable (log : P → R) (ask : R → List B → Q)
    (answer : M → List B → Q → B) {p q : P} (same : log p = log q) (m : M) (n : Nat) :
    replies log ask answer (p,m) n = replies log ask answer (q,m) n := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [replies, ih, same]

theorem recoverIff [Nonempty P] (log : P → R) (goal : P → A) (m : M) :
    (∃ read : R × M → A, ∀ w : P × M, read (evidence log w) = goal w.1) ↔
      ∀ p q, log p = log q → goal p = goal q := by
  classical
  constructor
  · rintro ⟨read,correct⟩ p q same
    have eq : evidence log (p,m) = evidence log (q,m) := Prod.ext same rfl
    exact (correct (p,m)).symm.trans ((congrArg read eq).trans (correct (q,m)))
  · intro constant
    -- Only realized archives are queried. A default value requires P inhabited.
    let base := Classical.choice (inferInstance : Nonempty P)
    refine ⟨fun r => goal (if h : ∃ p, log p = r.1 then Classical.choose h else base), ?_⟩
    intro w
    have ex : ∃ p, log p = (evidence log w).1 := ⟨w.1,rfl⟩
    simp only [dif_pos ex]
    exact constant _ _ (Classical.choose_spec ex)


-- Compressing receipts must preserve all compatible routes, even on
-- ambiguous cases. It is enough to distinguish unequal answer sets.
theorem projectionIff (log : P → R) (goal : P → A) (project : R → B) :
    (∀ p, possible (project ∘ log) goal p = possible log goal p) ↔
      ∀ p q, project (log p) = project (log q) →
        possible log goal p = possible log goal q := by
  constructor
  · intro good p q eq
    rw [← good p, ← good q]
    funext a
    simp only [possible, Function.comp_apply, eq]
  · intro same p
    funext a
    apply propext
    constructor
    · rintro ⟨q,e,h⟩
      rw [same p q (Eq.symm e)]
      exact ⟨q,rfl,h⟩
    · rintro ⟨q,e,h⟩
      exact ⟨q,congrArg project e,h⟩

-- If the uninspected future may drift arbitrarily, old observations and
-- all post-attempt replies may agree even for different target histories.
theorem drift (goal : P → A) (p q : P) (diff : goal p ≠ goal q) (m : M) :
    ¬∃ read : P × M → A, ∀ old now : P, read (old,m) = goal now := by
  rintro ⟨read,correct⟩
  exact diff ((correct p p).symm.trans (correct p q))

end Observed
