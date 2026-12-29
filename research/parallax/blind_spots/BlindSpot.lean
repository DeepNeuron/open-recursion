import Std

/- The observation includes all information available before a decision.
   Case indices belong to the auditor. The decision maker cannot use them. -/
namespace BlindSpot
variable {C O A Q R L : Type}

def Fits (v : C → O) (ok : C → A → Prop) :=
  ∃ f : O → A, ∀ c, ok c (f (v c))

theorem fits_iff [Nonempty A] (v : C → O) (ok : C → A → Prop) :
    Fits v ok ↔ ∀ o, ∃ a, ∀ c, v c = o → ok c a := by
  constructor
  · rintro ⟨f,h⟩ o
    exact ⟨f o, fun c eq => eq ▸ h c⟩
  · intro h
    exact ⟨fun o => Classical.choose (h o),
      fun c => Classical.choose_spec (h (v c)) c rfl⟩

/-- Re-encoding known answers, including an entire panel of functions of v,
    cannot repair an insufficient view. -/
theorem postprocess (v : C → O) (ok : C → A → Prop) (p : O → R)
    (h : Fits (p ∘ v) ok) : Fits v ok := by
  obtain ⟨f,hf⟩ := h
  exact ⟨f ∘ p,hf⟩

/-- Even adaptive questioning preserves equality if every eligible
    instrument is constant on the original classes. Fix any random tape. -/
inductive Protocol (Q R A : Type) where
  | done (a : A)
  | ask (q : Q) (next : R → Protocol Q R A)

def run (read : Q → C → R) (c : C) : Protocol Q R A → A
  | .done a => a
  | .ask q next => run read c (next (read q c))

theorem same_run (v : C → O) (read : Q → C → R)
    (internal : ∀ q x y, v x = v y → read q x = read q y)
    (x y : C) (eq : v x = v y) (p : Protocol Q R A) :
    run read x p = run read y p := by
  induction p with
  | done => rfl
  | ask q next ih =>
    simp only [run,internal q x y eq]
    exact ih _

/-- The exact boundary for any sound alarm about a latent property.
    A compatible counterexample prevents an alarm at that transcript. -/
theorem alarm_iff (obs : C → O) (bad : C → Prop) (o : O) :
    (∃ alarm : O → Prop, (∀ c, alarm (obs c) → bad c) ∧ alarm o) ↔
    ∀ c, obs c = o → bad c := by
  constructor
  · rintro ⟨alarm,sound,yes⟩ c eq
    exact sound c (eq.symm ▸ yes)
  · exact fun h => ⟨fun t => t = o,h,rfl⟩

/-- Label capacity is an in-sample existential statement. Nothing here
    supplies a measurable instrument that would produce the label. -/
def Repair (v : C → O) (ok : C → A → Prop) (L : Type) :=
  ∃ tag : C → L, Fits (fun c => (v c, tag c)) ok

def Covered (v : C → O) (ok : C → A → Prop) (L : Type) :=
  ∀ o, ∃ menu : L → A, ∀ c, v c = o → ∃ i, ok c (menu i)

theorem repair_iff (v : C → O) (ok : C → A → Prop) :
    Repair v ok L ↔ Covered v ok L := by
  constructor
  · rintro ⟨tag,f,h⟩ o
    refine ⟨fun i => f (o,i), ?_⟩
    rintro c rfl
    exact ⟨tag c,h c⟩
  · intro h
    let menu := fun o => Classical.choose (h o)
    have matchCase (c : C) : ∃ i, ok c (menu (v c) i) :=
      Classical.choose_spec (h (v c)) c rfl
    exact ⟨fun c => Classical.choose (matchCase c),
      fun z => menu z.1 z.2,fun c => Classical.choose_spec (matchCase c)⟩

/-- A single global set of exceptions. The same budget cannot be
    separately spent in each observation class. -/
theorem robust_iff [Nonempty L] (v : C → O) (ok : C → A → Prop) (t : Nat) :
    (∃ skipped : List C, skipped.length ≤ t ∧
      Repair v (fun c a => c ∈ skipped ∨ ok c a) L) ↔
    ∃ menu : O → L → A, ∃ skipped : List C, skipped.length ≤ t ∧
      ∀ c, c ∉ skipped → ∃ i, ok c (menu (v c) i) := by
  classical
  constructor
  · rintro ⟨skipped,b,h⟩
    have cov := (repair_iff _ _).mp h
    refine ⟨fun o => Classical.choose (cov o),skipped,b,?_⟩
    intro c keep
    obtain ⟨i,hi⟩ := Classical.choose_spec (cov (v c)) c rfl
    exact ⟨i,hi.resolve_left keep⟩
  · rintro ⟨menu,skipped,b,h⟩
    -- An ignored case also needs a syntactic label.
    refine ⟨skipped,b,(repair_iff _ _).mpr ?_⟩
    intro o
    refine ⟨menu o,?_⟩
    rintro c rfl
    by_cases e : c ∈ skipped
    · exact ⟨Classical.choice (inferInstance : Nonempty L),Or.inl e⟩
    obtain ⟨i,hi⟩ := h c e
    exact ⟨i,Or.inr hi⟩

def Conflict (ok : C → A → Prop) (s : C → Prop) :=
  ¬ ∃ a, ∀ c, s c → ok c a

def Uniform {X : Type} (v : C → X) (s : C → Prop) :=
  ∀ x y, s x → s y → v x = v y

def Splits (read : Q → C → R) (s : C → Prop) :=
  ∃ q x y, s x ∧ s y ∧ read q x ≠ read q y

/-- A chosen library Q works exactly when every old conflict is split.
    There is no need to distinguish all pairs inside a class. -/
theorem library_iff [Nonempty A] (v : C → O) (ok : C → A → Prop)
    (read : Q → C → R) :
    Fits (fun c => (v c, fun q => read q c)) ok ↔
    ∀ s, Uniform v s → Conflict ok s → Splits read s := by
  classical
  constructor
  · rintro ⟨f,h⟩ s uniform conflict
    apply Classical.byContradiction
    intro no
    apply conflict
    by_cases existsCase : ∃ x, s x
    · obtain ⟨x,hx⟩ := existsCase
      refine ⟨f (v x,fun q => read q x),?_⟩
      intro y hy
      have same : (v y, fun q => read q y) = (v x,fun q => read q x) := by
        refine Prod.ext (uniform y x hy hx) (funext fun q => ?_)
        exact Classical.byContradiction fun ne => no ⟨q,y,x,hy,hx,ne⟩
      exact same ▸ h y
    · exact ⟨Classical.choice (inferInstance : Nonempty A),fun y hy => False.elim (existsCase ⟨y,hy⟩)⟩
  · intro split
    apply (fits_iff _ _).mpr
    rintro ⟨o,r⟩
    let s := fun c => (v c, fun q => read q c) = (o,r)
    apply Classical.byContradiction
    intro bad
    have u : Uniform v s := fun x y hx hy => congrArg Prod.fst (hx.trans hy.symm)
    obtain ⟨q,x,y,hx,hy,ne⟩ := split s u bad
    exact ne (congrArg (fun z : O × (Q → R) => z.2 q) (hx.trans hy.symm))

end BlindSpot
