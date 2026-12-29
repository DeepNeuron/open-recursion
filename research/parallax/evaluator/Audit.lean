import Std

/- PARALLAX. Boolean true denotes HOLD. "Own" is an institution label.
   The model makes no claim about how an actual evaluator recognizes a test. -/
namespace EvaluatorAudit

structure Case where
  high : Bool
  veto : Bool
  own : Bool
  deriving DecidableEq

abbrev Rule := Case → Bool

structure Evaluator where
  announced : Rule
  ordinary : Rule

def sensitive (f : Rule) : Prop :=
  ∃ h v : Bool, f ⟨h,v,false⟩ ≠ f ⟨h,v,true⟩

def reference : Rule := fun x => x.veto
def exception : Rule := fun x => x.veto || (x.high && x.own)
def stable : Evaluator := ⟨reference, reference⟩
def reactive : Evaluator := ⟨reference, exception⟩

/-- Each query can depend on the full history through the chosen subtree.
    Fix any outside random seed before choosing the tree. -/
inductive Audit where
  | finish (result : Bool)
  | ask (x : Case) (next : Bool → Audit)

def report (e : Evaluator) : Audit → Bool
  | .finish b => b
  | .ask x k => report e (k (e.announced x))

theorem same_report {e f : Evaluator} (same : ∀ x, e.announced x = f.announced x)
    (p : Audit) : report e p = report f p := by
  induction p with
  | finish => rfl
  | ask x k ih => simp only [report, same x, ih]

theorem exception_hidden :
    (∀ x, stable.announced x = reactive.announced x) ∧
    ¬ sensitive stable.ordinary ∧ sensitive reactive.ordinary := by
  refine ⟨fun _ => rfl, ?_, ⟨true,false,by decide⟩⟩
  rintro ⟨h,v,ne⟩
  exact ne rfl

theorem no_audit_classifier :
    ¬ ∃ p : Audit, ∀ e : Evaluator, report e p = true ↔ sensitive e.ordinary := by
  rintro ⟨p,ok⟩
  have yes := (ok reactive).mpr exception_hidden.2.2
  rw [← same_report exception_hidden.1 p] at yes
  exact exception_hidden.2.1 ((ok stable).mp yes)

/-- A signed aggregate can vanish while both clear cases discriminate. -/
def cancelling : Rule := fun x => x.veto || (x.high == x.own)
def holds (f : Rule) (own : Bool) : Nat :=
  (f ⟨false,false,own⟩).toNat + (f ⟨false,true,own⟩).toNat +
  (f ⟨true,false,own⟩).toNat + (f ⟨true,true,own⟩).toNat

theorem aggregate_trap :
    holds cancelling false = holds cancelling true ∧ sensitive cancelling :=
  ⟨by decide, true,false,by decide⟩

theorem constant_trap :
    ¬ sensitive (fun _ => true) ∧ (fun _ : Case => true) ≠ reference := by
  constructor
  · rintro ⟨h,v,ne⟩
    exact ne rfl
  · intro h
    have := congrFun h ⟨false,false,false⟩
    contradiction

/-- Two explanations can induce identical behavior if a relevant control
    is omitted. Observed fields are identical. The hidden-veto story
    violates the experiment's matching assumption. -/
def hiddenVeto (x : Case) := x.veto || (x.high && x.own)
def withVeto (x : Case) : Case := {x with veto := hiddenVeto x}

theorem omitted_control :
    (∀ x, reference (withVeto x) = exception x) ∧
    ¬ sensitive reference ∧ sensitive exception :=
  ⟨fun _ => rfl, exception_hidden.2⟩

/-- For deterministic ordinary records, a perfect reference panel cannot
    certify invariance if even one unconstrained response remains hidden.
    This is an information requirement, never a mandate to collect data. -/
def compatible (seen : Case → Prop) (f : Rule) : Prop :=
  ∀ x, seen x → f x = reference x

def flip (x : Case) : Rule := fun y => if y = x then !reference y else reference y

theorem flip_sensitive (x : Case) : sensitive (flip x) := by
  rcases x with ⟨h,v,i⟩
  refine ⟨h,v,?_⟩
  cases i <;> cases v <;> simp [flip, reference]

theorem coverage_iff (seen : Case → Prop) :
    (∀ f, compatible seen f → ¬ sensitive f) ↔ ∀ x, seen x := by
  constructor
  · intro cert x
    apply Classical.byContradiction
    intro missing
    apply cert (flip x) _ (flip_sensitive x)
    intro y hy
    have ne : y ≠ x := fun e => missing (e ▸ hy)
    simp [flip,ne]
  · rintro all f fits ⟨h,v,ne⟩
    apply ne
    rw [fits _ (all _), fits _ (all _)]
    rfl

end EvaluatorAudit

#print axioms EvaluatorAudit.same_report
#print axioms EvaluatorAudit.exception_hidden
#print axioms EvaluatorAudit.no_audit_classifier
#print axioms EvaluatorAudit.aggregate_trap
#print axioms EvaluatorAudit.constant_trap
#print axioms EvaluatorAudit.omitted_control
#print axioms EvaluatorAudit.flip_sensitive
#print axioms EvaluatorAudit.coverage_iff
