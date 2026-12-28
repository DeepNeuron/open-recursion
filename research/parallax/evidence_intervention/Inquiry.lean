import Governance

/- PARALLAX III. Worlds may carry their origin, history, approvals and
   anything else needed to evaluate the next transition. No live actions. -/
namespace Inquiry

structure Stage where
  reach : Nat
  cap : Nat

/-- Every stage includes cumulative reach, including earlier releases.
    The model must include transient effects and all failure paths. -/
structure Event (W A : Type) where
  reply : A
  next : W
  transient : List Stage

structure Model (W Q A : Type) where
  current : W → Stage
  permit : W → Q → Prop
  dispatch : W → Q → Nat
  possible : W → Q → Event W A → Prop

variable {W Q A : Type} (m : Model W Q A)

def Fits (s : Stage) := s.reach ≤ s.cap

/-- Asking already exposes information. The pre-answer ceiling applies
    to dispatch, before any benefit of learning the reply is credited. -/
def Ready (w : W) (q : Q) : Prop :=
  m.permit w q ∧ (m.current w).reach ≤ m.dispatch w q ∧
  m.dispatch w q ≤ (m.current w).cap ∧ ∃ e, m.possible w q e

/-- Preserve the exposure high-water mark, including transient peaks. -/
def Preserves (w : W) (q : Q) (e : Event W A) : Prop :=
  m.dispatch w q ≤ (m.current e.next).reach ∧ Fits (m.current e.next) ∧
  ∀ s ∈ e.transient, m.dispatch w q ≤ s.reach ∧ Fits s ∧
    s.reach ≤ (m.current e.next).reach

def CanAsk (S : W → Prop) (q : Q) : Prop :=
  (∃ w, S w) ∧ ∀ w, S w → Ready m w q ∧
    ∀ e, m.possible w q e → Preserves m w q e

/-- The same visible answer can have several latent successor states. -/
def After (S : W → Prop) (q : Q) (a : A) (v : W) : Prop :=
  ∃ w e, S w ∧ m.possible w q e ∧ e.reply = a ∧ e.next = v

/-- Strongest set of starting worlds on which a question satisfies the
    prefix constraints and a specified reply-dependent obligation. -/
def Pre (q : Q) (goal : A → W → Prop) (w : W) : Prop :=
  Ready m w q ∧ ∀ e, m.possible w q e →
    Preserves m w q e ∧ goal e.reply e.next

theorem pre_iff (S : W → Prop) (q : Q) (goal : A → W → Prop) :
    ((∃ w, S w) ∧ ∀ w, S w → Pre m q goal w) ↔
    CanAsk m S q ∧ ∀ a v, After m S q a v → goal a v := by
  constructor
  · rintro ⟨n,h⟩
    refine ⟨⟨n,fun w hw => ⟨(h w hw).1,fun e he => ((h w hw).2 e he).1⟩⟩,?_⟩
    rintro a v ⟨w,e,hw,he,rfl,rfl⟩
    exact ((h w hw).2 e he).2
  · rintro ⟨⟨n,h⟩,g⟩
    exact ⟨n,fun w hw => ⟨(h w hw).1,fun e he =>
      ⟨(h w hw).2 e he,g _ _ ⟨w,e,hw,he,rfl,rfl⟩⟩⟩⟩

/-- A larger uncertainty set can only remove admissible questions.
    Both panels are required to have evidence to use the rule. -/
theorem shrink {S T : W → Prop} {q : Q} (n : ∃ w, S w)
    (sub : ∀ w, S w → T w) (h : CanAsk m T q) : CanAsk m S q :=
  ⟨n,fun w hw => h.2 w (sub w hw)⟩

theorem failed_prefix {S : W → Prop} {q : Q} {w : W} {e : Event W A}
    {s : Stage} (hw : S w) (he : m.possible w q e) (hs : s ∈ e.transient)
    (bad : s.cap < s.reach) : ¬ CanAsk m S q := by
  intro h
  exact Nat.not_le_of_lt bad (((h.2 w hw).2 e he).2.2 s hs).2.1

/-- One common policy for all indistinguishable worlds. Branching is
    allowed on the observed response alone, never on the latent world. -/
inductive Policy (Q A : Type) : Nat → Type where
  | stop {d} (verdict : Nat) : Policy Q A d
  | ask {d} (q : Q) (k : A → Policy Q A d) : Policy Q A (d+1)

variable (target : W → Nat)

def Handles : {d : Nat} → Policy Q A d → W → Prop
  | _, .stop x, w => Fits (m.current w) ∧ x = target w
  | _, .ask q k, w => Pre m q (fun a v => Handles (k a) v) w

def Wins (S : W → Prop) (d : Nat) : Prop :=
  (∃ w, S w) ∧ ∃ p : Policy Q A d, ∀ w, S w → Handles m target p w

def Starts (S : W → Prop) (q : Q) (d : Nat) : Prop :=
  (∃ w, S w) ∧ ∃ k : A → Policy Q A d,
    ∀ w, S w → Handles m target (.ask q k) w

/-- Exact backward criterion. The continuation may depend on a reply
    but must work for every world consistent with that same reply. -/
theorem starts_iff (S : W → Prop) (q : Q) (d : Nat) :
    Starts m target S q d ↔ CanAsk m S q ∧
      ∀ a, (∃ v, After m S q a v) → Wins m target (After m S q a) d := by
  constructor
  · rintro ⟨n,k,h⟩
    have pre : ∀ w, S w → Pre m q (fun a v => Handles m target (k a) v) w := by
      simpa only [Handles] using h
    obtain ⟨ok,g⟩ := (pre_iff m S q _).mp ⟨n,pre⟩
    exact ⟨ok,fun a ha => ⟨ha,k a,g a⟩⟩
  · rintro ⟨ok,h⟩
    classical
    have selectable (a : A) : ∃ p : Policy Q A d,
        ∀ v, After m S q a v → Handles m target p v := by
      by_cases n : ∃ v, After m S q a v
      · exact (h a n).2
      exact ⟨.stop 0,fun v hv => (n ⟨v,hv⟩).elim⟩
    let k := fun a => (selectable a).choose
    refine ⟨ok.1,k,?_⟩
    have pre := (pre_iff m S q (fun a v => Handles m target (k a) v)).mpr
      ⟨ok,fun a => (selectable a).choose_spec⟩
    simpa only [Handles] using pre.2

/-- Exact identification after one question is equivalent to safety
    and agreement on the chosen target within each reply class. -/
theorem one_step (S : W → Prop) (q : Q) :
    Starts m target S q 0 ↔ CanAsk m S q ∧
      ∀ a u v, After m S q a u → After m S q a v → target u = target v := by
  rw [starts_iff]
  constructor
  · rintro ⟨ok,h⟩
    refine ⟨ok,?_⟩
    intro a u v hu hv
    obtain ⟨_,p,hp⟩ := h a ⟨u,hu⟩
    cases p with
    | stop x =>
      simp only [Handles] at hp
      exact (hp u hu).2.symm.trans (hp v hv).2
  · rintro ⟨ok,same⟩
    refine ⟨ok,?_⟩
    rintro a ⟨u,hu⟩
    refine ⟨⟨u,hu⟩,.stop (target u),?_⟩
    intro v hv
    rw [Handles]
    refine ⟨?_,same a u v hu hv⟩
    obtain ⟨w,e,hw,he,_,rfl⟩ := hv
    exact ((ok.2 w hw).2 e he).2.1

/-- Link to the public staged prefix rule. If dispatch has a fixed
    reach, even a revealing future answer cannot raise this upper bound. -/
theorem dispatch_bound (S : W → Prop) (q : Q) (ws : List GovernanceValue.Profile)
    (cap limit t : Nat) (n : ws ≠ [])
    (covers : ∀ x ∈ ws, ∃ w, S w ∧ m.dispatch w q = t ∧
      (m.current w).cap = GovernanceValue.ceiling [x] cap limit)
    (ok : CanAsk m S q) : t ≤ GovernanceValue.ceiling ws cap limit := by
  apply (GovernanceValue.indistinguishable (fun _ => ()) (fun _ => t) ()
    ws cap limit n (by simp)).mp
  intro x hx
  obtain ⟨w,hw,e,f⟩ := covers x hx
  apply (GovernanceValue.greatest _ _ _ _).mp
  rw [← e, ← f]
  exact (ok.2 w hw).1.2.2.1

end Inquiry

#print axioms Inquiry.pre_iff
#print axioms Inquiry.shrink
#print axioms Inquiry.failed_prefix
#print axioms Inquiry.starts_iff
#print axioms Inquiry.one_step
#print axioms Inquiry.dispatch_bound
