import Std

/- A world includes all decision-relevant uncertainty that remains.
   Can w r means that report r is possible in world w. The relation
   permits correlated, strategic and nondeterministic advice. -/
namespace Governance

variable {W R A S : Type}

def Sound (ok : W → A → Prop) (Can : W → R → Prop) (f : R → A) : Prop :=
  ∀ w r, Can w r → ok w (f r)

def Common (ok : W → A → Prop) (Can : W → R → Prop) (r : R) (a : A) : Prop :=
  ∀ w, Can w r → ok w a

/-- Unreachable reports have all actions in common. We require a nonempty
    action type to interpret this as ignoring unreachable reports. -/
theorem policy_iff (ok : W → A → Prop) (Can : W → R → Prop) :
    (∃ f, Sound ok Can f) ↔ ∀ r, ∃ a, Common ok Can r a := by
  constructor
  · rintro ⟨f,h⟩ r
    exact ⟨f r, fun w => h w r⟩
  · intro h
    exact ⟨fun r => Classical.choose (h r), fun w r => Classical.choose_spec (h r) w⟩

/-- A failing channel exposes a single report and a blocking world for
    each action. Repetitions are allowed, so for m actions at most m
    distinct worlds suffice. No search for evaluator reliability is used. -/
theorem obstruction_iff (ok : W → A → Prop) (Can : W → R → Prop) :
    (¬ ∃ f, Sound ok Can f) ↔
      ∃ r, ∃ reject : A → W, ∀ a, Can (reject a) r ∧ ¬ ok (reject a) a := by
  classical
  rw [policy_iff]
  constructor
  · intro fail
    obtain ⟨r,hr⟩ := Classical.not_forall.mp fail
    have block (a : A) : ∃ w, Can w r ∧ ¬ ok w a := by
      have no : ¬ Common ok Can r a := fun h => hr ⟨a,h⟩
      obtain ⟨w,hw⟩ := Classical.not_forall.mp no
      exact ⟨w, Classical.byContradiction (fun h => hw (fun c => False.elim (h c))),
             fun good => hw (fun _ => good)⟩
    exact ⟨r, fun a => Classical.choose (block a), fun a => Classical.choose_spec (block a)⟩
  · rintro ⟨r, reject, block⟩ h
    obtain ⟨a,ha⟩ := h r
    exact (block a).2 (ha (reject a) (block a).1)

/-- Any extra observation suffices exactly when it separates every
    obstruction. An obstruction can involve three or more worlds. -/
theorem separates_iff (ok : W → A → Prop) (Can : W → R → Prop)
    (seen : W → S) :
    (∃ f, Sound ok (fun w (p : R × S) => Can w p.1 ∧ seen w = p.2) f) ↔
    ∀ r (reject : A → W), (∀ a, Can (reject a) r ∧ ¬ ok (reject a) a) →
      ¬ ∃ s, ∀ a, seen (reject a) = s := by
  constructor
  · rintro ⟨f,h⟩ r reject bad ⟨s,hs⟩
    let a := f (r,s)
    exact (bad a).2 (h (reject a) (r,s) ⟨(bad a).1, hs a⟩)
  · intro splits
    apply Classical.byContradiction
    intro fail
    obtain ⟨⟨r,s⟩,reject,bad⟩ := (obstruction_iff ..).mp fail
    exact splits r reject (fun a => ⟨(bad a).1.1, (bad a).2⟩)
      ⟨s, fun a => (bad a).1.2⟩

/-- Even one report possible everywhere forces a fallback that works
    everywhere if every reachable outcome must be covered. -/
theorem common_report (ok : W → A → Prop) (Can : W → R → Prop)
    (r : R) (shared : ∀ w, Can w r) :
    (∃ f, Sound ok Can f) ↔ ∃ a, ∀ w, ok w a := by
  constructor
  · rintro ⟨f,h⟩
    exact ⟨f r, fun w => h w r (shared w)⟩
  · rintro ⟨a,h⟩
    exact ⟨fun _ => a, fun w _ _ => h w⟩

theorem unrestricted (ok : W → A → Prop) (r : R) (a : A) :
    Common ok (fun _ _ => True) r a ↔ ∀ w, ok w a :=
  ⟨fun h w => h w trivial, fun h w _ => h w⟩

theorem more_uncertainty (ok : W → A → Prop) {narrow broad : W → R → Prop}
    (le : ∀ w r, narrow w r → broad w r) {f : R → A}
    (h : Sound ok broad f) : Sound ok narrow f :=
  fun w r e => h w r (le w r e)

/-- A lottery whose every supported outcome must satisfy the same test
    cannot repair an empty intersection. No claim about expected utility. -/
theorem support_iff (ok : W → A → Prop) (Can : W → R → Prop) :
    (∃ support : R → A → Prop, (∀ r, ∃ a, support r a) ∧
      ∀ w r a, Can w r → support r a → ok w a) ↔ ∃ f, Sound ok Can f := by
  constructor
  · rintro ⟨support,nonempty,hs⟩
    apply (policy_iff ..).mpr
    intro r
    obtain ⟨a,ha⟩ := nonempty r
    exact ⟨a,fun w hw => hs w r a hw ha⟩
  · rintro ⟨f,h⟩
    refine ⟨fun r a => f r = a, fun r => ⟨f r,rfl⟩, ?_⟩
    rintro w r _ hr rfl
    exact h w r hr

/-- Tight for any nonempty action type. Each world excludes only itself.
    Removing any one world restores a common choice. -/
theorem tight (α : Type) :
    (¬ ∃ f, Sound (fun w a : α => w ≠ a) (fun _ (_ : Unit) => True) f) ∧
    (∀ omitted : α, ∃ f, Sound (fun w a : α => w ≠ a)
      (fun w (_ : Unit) => w ≠ omitted) f) := by
  constructor
  · rintro ⟨f,h⟩
    exact h (f ()) () trivial rfl
  · exact fun a => ⟨fun _ => a, fun _ _ e => e⟩

end Governance

#print axioms Governance.policy_iff
#print axioms Governance.obstruction_iff
#print axioms Governance.separates_iff
#print axioms Governance.common_report
#print axioms Governance.unrestricted
#print axioms Governance.more_uncertainty
#print axioms Governance.support_iff
#print axioms Governance.tight
