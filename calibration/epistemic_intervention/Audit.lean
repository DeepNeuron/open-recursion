import Policies
namespace Intervention

/-- The registry returns an entire topology each round. It may hide its
one link by reporting zero. The report can be coordinated with the reader.
This is a more informative channel than one allowed to give any answer. -/
abbrev Report := Nat × Link
abbrev Joint := Policy Probe Report
def joint (w : World) (q : Probe) (y : Report) :=
  accepts w q y.1 ∧ (y.2 = w.1 ∨ y.2 = 0)

def redact (a : Joint) : Plan :=
  a.map fun f h => f (h.map (fun x => (x,0)))
def ignoreRegistry (a : Plan) : Joint :=
  a.map fun f h => f (h.map Prod.fst)

/-- The adversary can always return the all-clear report. -/
theorem silence (w u : World) (a : Joint) (h : List Nat)
    (same : together accepts w u (redact a) h) :
    together joint w u a (h.map (fun x => (x,0))) := by
  induction a generalizing h with
  | nil => trivial
  | cons f fs ih =>
    change together accepts w u ((fun t => f (t.map (fun x => (x,0)))) :: redact fs) h at same
    obtain ⟨r,b,c,t⟩ := same
    exact ⟨(r,0),⟨b,.inr rfl⟩,⟨c,.inr rfl⟩,ih _ t⟩

theorem project (w u : World) (p : Plan) (h : List Report)
    (same : together joint w u (ignoreRegistry p) h) :
    together accepts w u p (h.map Prod.fst) := by
  induction p generalizing h with
  | nil => trivial
  | cons f fs ih =>
    change together joint w u ((fun t => f (t.map Prod.fst)) :: ignoreRegistry fs) h at same
    obtain ⟨r,b,c,t⟩ := same
    exact ⟨r.1,b.1,c.1,ih _ t⟩

theorem with_audit :
    (∃ a : Joint, identifies joint Prod.fst a ∧ a.length = 4) ∧
    (∀ a : Joint, identifies joint Prod.fst a → 4 ≤ a.length) ∧
    (identifies joint Prod.fst (fixed batch) ∧ batch.length = 5) ∧
    (∀ qs, identifies joint Prod.fst (fixed qs) → 5 ≤ qs.length) := by
  refine ⟨⟨ignoreRegistry adaptive,?_,rfl⟩,?_,⟨?_,rfl⟩,?_⟩
  · exact fun w u same => adaptive_ok w u (project w u adaptive [] same)
  · intro a ok
    have h : solves (redact a) := fun w u same => ok w u (silence w u a [] same)
    simpa [redact] using adaptive_lower _ h
  · intro w u same
    apply fixed_ok w u
    apply (fixed_iff _ _ _ _ _).mpr
    intro q mem
    obtain ⟨r,b,c⟩ := (fixed_iff _ _ _ _ _).mp same q mem
    exact ⟨r.1,b.1,c.1⟩
  · intro qs ok
    apply fixed_lower
    intro w u same
    apply ok w u
    apply (fixed_iff _ _ _ _ _).mpr
    intro q mem
    obtain ⟨r,b,c⟩ := (fixed_iff _ _ _ _ _).mp same q mem
    exact ⟨(r,0),⟨b,.inr rfl⟩,⟨c,.inr rfl⟩⟩

/-- Direct questions alone can be answered with the same denial forever. -/
def registry (w : World) (_ : Link) (report : Link) :=
  report = w.1 ∨ report = 0

theorem audit_alone (a : Policy Link Link) : ¬ identifies registry Prod.fst a :=
  audit_blind registry Prod.fst (0,0) (1,0) (by decide)
    (fun _ => ⟨0,.inr rfl,.inr rfl⟩) a

/-- A reader fault that migrates can suppress the only residual each round. -/
def moving (w : Link) (q : Probe) (y : Report) :=
  ∃ f : Port, joint (w,f) q y

theorem moving_impossible (a : Joint) : ¬ identifies moving id a := by
  apply audit_blind moving id 0 1 (by decide) _ a
  intro q
  refine ⟨(0,0),⟨0,Or.inl (zero _).symm,.inr rfl⟩,?_⟩
  cases hs : spill q 1 with
  | none => exact ⟨0,.inl (by simp [clean,hs]),.inr rfl⟩
  | some f => exact ⟨f,.inr (by simp [clean,hs]),.inr rfl⟩

/-- If a cause can suppress its own propagation in addition to denying its
existence, even an error-free downstream reader may see the quiet baseline. -/
def blocked (w : World) (q : Probe) (y : Report) :=
  joint w q y ∨ y = (0,0)

theorem blocked_impossible (a : Joint) : ¬ identifies blocked Prod.fst a :=
  audit_blind blocked Prod.fst (0,0) (1,0) (by decide)
    (fun _ => ⟨(0,0),.inr rfl,.inr rfl⟩) a
end Intervention
#print axioms Intervention.with_audit
#print axioms Intervention.audit_alone
#print axioms Intervention.moving_impossible
#print axioms Intervention.blocked_impossible
