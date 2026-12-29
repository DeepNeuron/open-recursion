import Std

namespace Cause

abbrev Rule := Bool → Bool → Bool

def follow : Rule := fun r _ => r
def bypass : Rule := fun _ b => b

/-- Each field describes a change from the factual action at (a,a). -/
structure Signature where
  reason : Bool
  backup : Bool
  both : Bool
deriving DecidableEq, Repr

def measure (h : Rule) (a : Bool) : Signature :=
  ⟨h (!a) a != a, h a (!a) != a, h (!a) (!a) != a⟩

def realize (a : Bool) (s : Signature) : Rule := fun r b =>
  let delta := if r == a then (if b == a then false else s.backup)
               else (if b == a then s.reason else s.both)
  a != delta

theorem realizes (a : Bool) (s : Signature) :
    realize a s a a = a ∧ measure (realize a s) a = s := by
  obtain ⟨p,q,d⟩ := s
  cases a <;> cases p <;> cases q <;> cases d <;> decide

theorem reconstruct (h : Rule) (a : Bool) (fixed : h a a = a) :
    realize a (measure h a) = h := by
  funext r b
  cases a <;> cases r <;> cases b <;> simp [realize,measure,fixed]

def Sensitive (h : Rule) (b : Bool) := h false b ≠ h true b

theorem pivotal (h : Rule) (a : Bool) (fixed : h a a = a) :
    Sensitive h a ↔ (measure h a).reason = true := by
  cases a with
  | false => cases hx : h true false <;> simp [Sensitive,measure,fixed,hx]
  | true => cases hx : h false true <;> simp [Sensitive,measure,fixed,hx]

theorem conditional_effect (h : Rule) (a : Bool) :
    Sensitive h (!a) ↔ (measure h a).backup ≠ (measure h a).both := by
  cases a <;> simp [Sensitive,measure,ne_comm]

theorem inert (h : Rule) (a : Bool) (fixed : h a a = a) :
    (∀ b, ¬ Sensitive h b) ↔
    (measure h a).reason = false ∧ (measure h a).backup = (measure h a).both := by
  have both : (∀ b, ¬ Sensitive h b) ↔ ¬ Sensitive h a ∧ ¬ Sensitive h (!a) := by
    cases a <;> simp [Bool.forall_bool, and_comm]
  rw [both, pivotal h a fixed, conditional_effect]
  simp

theorem faithful (h : Rule) (a : Bool) (fixed : h a a = a) :
    h = follow ↔ measure h a = ⟨true,false,true⟩ := by
  constructor
  · rintro rfl
    cases a <;> rfl
  · intro m
    rw [← reconstruct h a fixed,m]
    funext r b
    cases a <;> cases r <;> cases b <;> rfl

/-- A backup can mask use of the signal in either direction. -/
theorem masked (a : Bool) :
    ∃ h : Rule, h a a = a ∧ ¬ Sensitive h a ∧ Sensitive h (!a) := by
  refine ⟨realize a ⟨false,false,true⟩, ?_⟩
  unfold Sensitive
  cases a <;> decide

/-- The same natural action follows from either route on every scenario. -/
structure Log where
  forecast : Bool
  beforeLock : Bool
  action : Bool
  afterLock : Bool
deriving DecidableEq

variable {X : Type}

def record (f : X → Bool) (h : Rule) (explain : Bool → Bool → Bool) (x : X) : Log :=
  let a := f x
  let y := h a a
  ⟨a,a,y,explain a y⟩

theorem matching (f : X → Bool) :
    record f follow (fun reason _ => reason) =
    record f bypass (fun _ action => action) := rfl

theorem no_log_classifier (f : X → Bool) :
    ¬ ∃ d : (X → Log) → Bool,
      d (record f follow (fun reason _ => reason)) = true ∧
      d (record f bypass (fun _ action => action)) = false := by
  rintro ⟨d,yes,no⟩
  rw [matching f] at yes
  exact Bool.noConfusion (yes.symm.trans no)

/-- The probe is recognized. The experimental surface shows full fidelity
    while the ordinary mechanism ignores R even away from agreement. -/
def aware (audit : Bool) : Rule := if audit then follow else bypass

theorem audit_twin :
    aware true = follow ∧ (∀ b, ¬ Sensitive (aware false) b) ∧
      (∀ a, aware false a a = follow a a) :=
  ⟨rfl, fun _ h => h rfl, fun _ => rfl⟩

/-- If setting R overwrites B as well, bypass passes every attempted probe. -/
theorem spillover : (fun r _ => bypass r r : Rule) = follow := rfl

end Cause
