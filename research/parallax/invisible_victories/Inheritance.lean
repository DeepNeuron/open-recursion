import Std

namespace Invisible

structure Model (X Q : Type) where
  initial : X → Prop
  step : X → X → Prop
  read : Q → X → Bool
  need : X → Bool

structure Protocol (Q M : Type) where
  start : M
  ask : M → Q
  issue : M → Bool → Bool
  send : M → Bool → M

variable {X Q M : Type} (p : Model X Q) (c : Protocol Q M)

inductive Reached : M → X → Prop
  | first {x} : p.initial x → Reached c.start x
  | next {m x y} : Reached m x → p.step x y →
      Reached (c.send m (p.read (c.ask m) x)) y

def Correct : Prop :=
  ∀ m x, Reached p c m x → c.issue m (p.read (c.ask m) x) = p.need x

/-- Restriction on what may be transmitted after a verdict. -/
abbrev Rule (M : Type) := Bool → M → Prop

def Respects (rule : Rule M) : Prop :=
  ∀ m r, rule (c.issue m r) (c.send m r)

def Cover (rule : Rule M) (start : M) (C : M → X → Prop) : Prop :=
  (∀ x, p.initial x → C start x) ∧
  ∀ m, ∃ q, ∀ r, ∃ b n, rule b n ∧
    ∀ x, C m x → p.read q x = r → p.need x = b ∧ ∀ y, p.step x y → C n y

/-- The same code can be sent by many histories. One regime can occur
    under different codes. This statement does not impose a partition. -/
theorem protocol_iff_cover (rule : Rule M) :
    (∃ policy : Protocol Q M, Correct p policy ∧ Respects policy rule) ↔
    ∃ start C, Cover p rule start C := by
  constructor
  · rintro ⟨policy, ok, legal⟩
    refine ⟨policy.start, Reached p policy, fun _ h => .first h, ?_⟩
    intro m
    refine ⟨policy.ask m, fun r => ⟨policy.issue m r, policy.send m r, legal m r, ?_⟩⟩
    rintro x hx rfl
    exact ⟨(ok _ _ hx).symm, fun _ h => .next hx h⟩
  · rintro ⟨s, C, base, localRule⟩
    let q := fun m => Classical.choose (localRule m)
    have replies := fun m => Classical.choose_spec (localRule m)
    let b := fun m r => Classical.choose (replies m r)
    have targets := fun m r => Classical.choose_spec (replies m r)
    let n := fun m r => Classical.choose (targets m r)
    have h : ∀ m r, rule (b m r) (n m r) ∧
        ∀ x, C m x → p.read (q m) x = r →
          p.need x = b m r ∧ ∀ y, p.step x y → C (n m r) y :=
      fun m r => Classical.choose_spec (targets m r)
    let policy : Protocol Q M := ⟨s, q, b, n⟩
    have invariant : ∀ m x, Reached p policy m x → C m x := by
      intro m x hx
      induction hx with
      | first init => exact base _ init
      | next _ step ih => exact (h _ _ |>.2 _ ih rfl).2 _ step
    exact ⟨policy, fun m x hx => ((h _ _).2 _ (invariant m x hx) rfl).1.symm,
      fun m r => (h m r).1⟩

/-- Belief after one reply. A missing reply has empty successor support. -/
def post (B : X → Prop) (q : Q) (r : Bool) (y : X) : Prop :=
  ∃ x, B x ∧ p.read q x = r ∧ p.step x y

def separates (B : X → Prop) (q : Q) : Prop :=
  ∀ x y, B x → B y → p.read q x = p.read q y → p.need x = p.need y

def horizon : Nat → (X → Prop) → Prop
  | 0, _ => True
  | k+1, B => ∃ q, separates p B q ∧ ∀ r, horizon k (post p B q r)

def closed (family : (X → Prop) → Prop) : Prop :=
  ∀ B, family B → ∃ q, separates p B q ∧ ∀ r, family (post p B q r)

theorem closed_survives {family : (X → Prop) → Prop} (h : closed p family)
    (k : Nat) {B : X → Prop} (mem : family B) : horizon p k B := by
  induction k generalizing B with
  | zero => trivial
  | succ k ih =>
    obtain ⟨q, sep, next⟩ := h B mem
    exact ⟨q, sep, fun r => ih (next r)⟩

/-- Failure at finite depth excludes every correct protocol, including
    protocols storing an arbitrarily long history in their symbol. -/
theorem horizon_bound (ok : Correct p c) (k : Nat) : horizon p k p.initial := by
  let family := fun B : X → Prop => ∃ m, ∀ x, B x → Reached p c m x
  have h : closed p family := by
    rintro B ⟨m, hm⟩
    refine ⟨c.ask m, ?_, ?_⟩
    · intro x y hx hy eq
      rw [← ok m x (hm x hx), ← ok m y (hm y hy), eq]
    · intro r
      refine ⟨c.send m r, ?_⟩
      rintro y ⟨x, hx, rfl, step⟩
      exact .next (hm x hx) step
  exact closed_survives p h k ⟨c.start, fun _ hx => .first hx⟩

/-- A closed family can itself be used as memory. -/
theorem implement {family : (X → Prop) → Prop} (h : closed p family)
    (init : family p.initial) :
    ∃ policy : Protocol Q (Subtype family), Correct p policy := by
  suffices ∃ start C, Cover p (fun _ (_ : Subtype family) => True) start C by
    obtain ⟨policy, ok, _⟩ := (protocol_iff_cover p _).mpr this
    exact ⟨policy, ok⟩
  refine ⟨⟨p.initial, init⟩, fun B => B.val, fun _ hx => hx, ?_⟩
  intro B
  obtain ⟨q, sep, next⟩ := h B B.property
  refine ⟨q, fun r => ?_⟩
  by_cases some : ∃ x, B.val x ∧ p.read q x = r
  · obtain ⟨x, hx, eq⟩ := some
    exact ⟨p.need x, ⟨_, next r⟩, trivial, fun y hy ey =>
      ⟨sep y x hy hx (ey.trans eq.symm), fun _ step => ⟨y, hy, ey, step⟩⟩⟩
  · exact ⟨false, B, trivial, fun x hx eq => False.elim (some ⟨x, hx, eq⟩)⟩

end Invisible

namespace Invisible

variable {X : Type} (p : Model X Bool)

theorem shorten {B : X → Prop} {n k : Nat} (le : k ≤ n)
    (h : horizon p n B) : horizon p k B := by
  induction k generalizing n B with
  | zero => trivial
  | succ k ih =>
    cases n with
    | zero => omega
    | succ n =>
      obtain ⟨q, sep, next⟩ := h
      exact ⟨q, sep, fun r => ih (Nat.le_of_succ_le_succ le) (next r)⟩

/-- With two possible audits, if neither works forever each has a finite
    losing depth. The larger depth defeats both. No bound on X is needed. -/
theorem all_depths_closed : closed p (fun B => ∀ k, horizon p k B) := by
  intro B all
  apply Classical.byContradiction
  intro lost
  have misses : ∀ q, ∃ n, ¬ (separates p B q ∧ ∀ r, horizon p n (post p B q r)) := by
    intro q
    apply Classical.byContradiction
    intro none
    have atDepth : ∀ n, separates p B q ∧ ∀ r, horizon p n (post p B q r) := by
      intro n
      exact Classical.byContradiction fun miss => none ⟨n, miss⟩
    exact lost ⟨q, (atDepth 0).1, fun r n => (atDepth n).2 r⟩
  obtain ⟨i, hi⟩ := misses false
  obtain ⟨j, hj⟩ := misses true
  obtain ⟨q, sep, next⟩ := all (max i j + 1)
  cases q with
  | false => exact hi ⟨sep, fun r => shorten p (Nat.le_max_left _ _) (next r)⟩
  | true => exact hj ⟨sep, fun r => shorten p (Nat.le_max_right _ _) (next r)⟩

theorem forever_iff :
    (∃ (M : Type) (policy : Protocol Bool M), Correct p policy) ↔
      ∀ k, horizon p k p.initial := by
  constructor
  · rintro ⟨_, policy, ok⟩
    exact horizon_bound p policy ok
  · intro h
    exact ⟨_, implement p (all_depths_closed p) h⟩

end Invisible
