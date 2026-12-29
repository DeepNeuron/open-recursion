import Incentive

namespace Reason

variable {W Q O X V : Type}

/-- A fixed random seed can be included in 'pick'. Each next question can
    depend on all previous answers. -/
def trace (reply : W → Q → O) (pick : List O → Q) (w : W) : Nat → List O
  | 0 => []
  | n+1 =>
    let history := trace reply pick w n
    reply w (pick history) :: history

theorem blind (reply : W → Q → O) (pick : List O → Q) (w v : W)
    (same : ∀ q, reply w q = reply v q) (n : Nat) :
    trace reply pick w n = trace reply pick v n := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [trace, ih, same]

theorem cannot_decide (view : W → V) (claim : W → Prop)
    (w v : W) (same : view w = view v) (yes : claim w) (no : ¬ claim v) :
    ¬ ∃ d : V → Prop, ∀ z, d (view z) ↔ claim z := by
  rintro ⟨d,ok⟩
  have pos := (ok w).mpr yes
  rw [same] at pos
  exact no ((ok v).mp pos)

theorem rephrase (view : W → V) (w v : W) (same : view w = view v)
    (translate : Q → V → O) : ∀ q, translate q (view w) = translate q (view v) :=
  fun q => congrArg (translate q) same

/-- No judgment channel. Even perfect behavior is compatible with a
    constant reference that disagrees with the proposal at the chosen point. -/
theorem no_reference (r : Order X) (f : X → Prop) (hf : Up r f) (x : X)
    (seen : X × Rail → Prop) (missing : ∀ a, ¬ seen (a,.judge)) :
    ¬ Cert (joint r) (goal f) seen := by
  intro cert
  let g := fun p : X × Rail => if p.2 = .judge then ¬ f x else f p.1
  have hg : Up (joint r) g := by
    rw [admissible]
    constructor
    · intro i a b ab
      cases i <;> simp [g]
      all_goals exact hf ab
    · simp [g]
  have eq := cert g hg (by
    rintro ⟨a,i⟩ hi
    cases i
    · exact (missing a hi).elim
    · simp [g,goal]
    · simp [g,goal]) (x,.judge)
  simp [g,goal] at eq

/-- An unrecorded motive tag can vary even when every observed bit is fixed. -/
theorem motive_twin (x : X) :
    ¬ ∃ d : X → Prop, ∀ z : X × Bool, d z.1 ↔ z.2 = true :=
  cannot_decide Prod.fst (fun z : X × Bool => z.2 = true)
    (x,true) (x,false) rfl rfl (by simp)

/-- An action following a recognition register and a parallel decision
    computed directly from facts agree whenever the register is accurate. -/
def follows (_facts report : Bool) := report
def parallel (facts _report : Bool) := facts

theorem observational (facts : Bool) :
    follows facts facts = parallel facts facts := rfl

theorem intervene (facts report : Bool) :
    follows facts report ≠ parallel facts report ↔ report ≠ facts := Iff.rfl

end Reason
