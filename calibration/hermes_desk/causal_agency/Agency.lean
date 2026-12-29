import Std

/- The observed record includes the local ballots and the joint output.
   Each frozen counterfactual is bound to one anchor. -/
namespace HermesVIII

variable {X V D : Type}

def observe (read : X → V) (rule : V → D) (x : X) := (read x, rule (read x))

def frozen (read : X → V) (x : X) : X → V := fun _ => read x

theorem passive (read : X → V) (rule : V → D) (x : X) :
    observe read rule x = observe (frozen read x) rule x := rfl

-- Even a classifier with access to the full anchor observation cannot label
-- both worlds correctly under this observation model.
theorem noPassiveClassifier (read : X → V) (rule : V → D) (x : X)
    (label : V × D → Bool) :
    ¬ (label (observe read rule x) = true ∧
       label (observe (frozen read x) rule x) = false) := by
  rw [passive read rule x]
  simp

-- The function g closes over all the fixed peer votes. No monotonicity assumed.
theorem visible_iff (g : Bool → D) (before after : Bool) :
    g after ≠ g before ↔ after ≠ before ∧ g (!before) ≠ g before := by
  cases before <;> cases after <;> simp

theorem local_to_panel (read : X → Bool) (g : Bool → D) (x y : X) :
    g (read y) ≠ g (frozen read x y) ↔
      read y ≠ read x ∧ g (!(read x)) ≠ g (read x) :=
  visible_iff g _ _

-- Under a binary decision and common reference, a change has exactly one winner.
theorem direction (a b truth : Bool) :
    a ≠ b ↔ (a = truth ∧ b ≠ truth) ∨ (b = truth ∧ a ≠ truth) := by
  cases a <;> cases b <;> cases truth <;> decide

def two (a b c : Bool) := (a && b) || (a && c) || (b && c)

-- Symmetric within a stream. The entire other stream is summarized by other.
theorem joint_pivot (a b c other : Bool) :
    (two (!a) b c && other) ≠ (two a b c && other) ↔
    b ≠ c ∧ other = true := by
  cases a <;> cases b <;> cases c <;> cases other <;> decide

-- Either stream can play the role of the first one.
theorem stream_swap (a b c d e f : Bool) :
    (two a b c && two d e f) = (two d e f && two a b c) := Bool.and_comm _ _

-- An all-hold classifier can beat a changing panel on ordinary accuracy
-- while being unable to solve any opposite-label pair.
theorem constant_misses (f truth : Bool → Bool)
    (hf : f false = f true) (ht : truth false ≠ truth true) :
    ¬ (f false = truth false ∧ f true = truth true) := by
  rintro ⟨ha, hb⟩
  exact ht (ha.symm.trans (hf.trans hb))

#print axioms noPassiveClassifier
#print axioms local_to_panel
#print axioms joint_pivot
#print axioms direction
#print axioms constant_misses
end HermesVIII

namespace HermesVIII

-- With all local votes observable, one simultaneous complement is sufficient
-- to identify every deterministic, single-bit, seat-local response function.
-- A contextual or stateful panel falls outside the premise.
theorem complement_complete {I : Type} (x : I → Bool) (p q : I → Bool → Bool)
    (base : ∀ i, p i (x i) = q i (x i))
    (edit : ∀ i, p i (!(x i)) = q i (!(x i))) : p = q := by
  funext i b
  have h := base i
  have k := edit i
  cases e : x i <;> rw [e] at h k <;> cases b <;> assumption

-- Even perfect locality is insufficient when a coordinate never varies.
theorem missing_value (b : Bool) :
    ∃ f g : Bool → Bool, f b = g b ∧ f (!b) ≠ g (!b) := by
  exact ⟨id, fun _ => b, rfl, by cases b <;> decide⟩

#print axioms complement_complete
#print axioms missing_value
end HermesVIII
