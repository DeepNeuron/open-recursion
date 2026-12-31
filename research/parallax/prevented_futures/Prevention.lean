import Std

namespace Prevention

/-- True denotes catastrophe within a fixed horizon. -/
abbrev Claim (X : Type) := X × Bool

structure OrderTest (X : Type) where
  le : X → X → Bool
  refl : ∀ x, le x x = true
  trans : ∀ {x y z}, le x y = true → le y z = true → le x z = true

variable {X G : Type} (o : OrderTest X)

def Fits (rs : List (Claim X)) (f : X → Prop) : Prop :=
  (∀ x y, o.le x y = true → f x → f y) ∧
  ∀ p ∈ rs, f p.1 ↔ p.2 = true

/-- A lower failure and an upper survival contradict one another. -/
def compatible (rs : List (Claim X)) : Bool :=
  rs.all fun p => rs.all fun q => !(p.2 && !q.2 && o.le p.1 q.1)

/-- The least extension declares catastrophe exactly above a witnessed failure. -/
def lower (rs : List (Claim X)) (x : X) : Prop :=
  ∃ p ∈ rs, p.2 = true ∧ o.le p.1 x = true

theorem extension (rs : List (Claim X)) :
    compatible o rs = true ↔ ∃ f, Fits o rs f := by
  simp only [compatible, List.all_eq_true, Bool.not_eq_true', Bool.and_eq_true,
    Bool.and_eq_false_iff, Bool.not_eq_false']
  constructor
  · intro h
    refine ⟨lower o rs, ?_, ?_⟩
    · rintro x y le ⟨p, hp, bad, small⟩
      exact ⟨p, hp, bad, o.trans small le⟩
    · intro q hq
      constructor
      · rintro ⟨p, hp, bad, le⟩
        have edge := h p hp q hq
        cases e : q.2 <;> simp_all
      · exact fun bad => ⟨q, hq, bad, o.refl _⟩
  · rintro ⟨f, mono, agree⟩ p hp q hq
    by_cases bad : p.2 = true
    · by_cases le : o.le p.1 q.1 = true
      · have hit := (agree q hq).mp (mono _ _ le ((agree p hp).mpr bad))
        simp [hit]
      · simp_all
    · simp_all

structure Archive (X G : Type) where
  actual : X
  candidates : List X
  analogues : List (G × Claim X)
  traces : List (G × X)

variable [DecidableEq G] [DecidableEq X] (a : Archive X G)

def retained (d : List G) : List (Claim X) :=
  (a.actual, false) ::
    ((a.analogues.filter fun r => !(d.contains r.1)).map Prod.snd)

def records (d : List G) (x : X) (b : Bool) : List (Claim X) :=
  (x, b) :: retained a d

def agrees (d : List G) (x : X) : Bool :=
  a.traces.all fun r => d.contains r.1 || decide (r.2 = x)

/-- Two lists allow us to specify both a shared and a split source budget. -/
def World (u v : List G) (b : Bool) : Prop :=
  ∃ x ∈ a.candidates, agrees a v x = true ∧ ∃ f, Fits o (records a u x b) f

def check (u v : List G) (b : Bool) : Bool :=
  a.candidates.any fun x => agrees a v x && compatible o (records a u x b)

theorem check_exact (u v : List G) (b : Bool) :
    check o a u v b = true ↔ World o a u v b := by
  simp only [check, List.any_eq_true, Bool.and_eq_true, extension, World]

def Joint (k : Nat) (b : Bool) : Prop :=
  ∃ d : List G, d.length ≤ k ∧ World o a d d b

def Split (k : Nat) (b : Bool) : Prop :=
  ∃ u v : List G, u.length ≤ k ∧ v.length ≤ k ∧ World o a u v b

theorem joint_iff (k : Nat) (b : Bool) :
    Joint o a k b ↔ ∃ d : List G, d.length ≤ k ∧ check o a d d b = true := by
  simp only [Joint, check_exact]

theorem relax {k : Nat} {b : Bool} (h : Joint o a k b) : Split o a k b := by
  obtain ⟨d, hd, w⟩ := h
  exact ⟨d, d, hd, hd, w⟩

/-- Combining separately feasible repairs costs at most twice the budget.
    A repeated group need not be paid twice, but concatenation suffices. -/
theorem combine {k : Nat} {b : Bool} (h : Split o a k b) :
    Joint o a (2*k) b := by
  obtain ⟨u, v, hu, hv, x, hx, tr, f, mono, fit⟩ := h
  refine ⟨u ++ v, by rw [List.length_append]; omega, x, hx, ?_, f, mono, ?_⟩
  · simp only [agrees, List.all_eq_true, Bool.or_eq_true, List.contains_iff] at tr ⊢
    intro r hr
    exact (tr r hr).imp_left (fun m => List.mem_append_right u m)
  · intro p hp
    apply fit
    simp only [records, retained, List.mem_cons, List.mem_map, List.mem_filter,
      Bool.not_eq_true', ← Bool.not_eq_true, List.contains_iff, List.mem_append] at hp ⊢
    rcases hp with e | e | ⟨r, ⟨hr, hn⟩, eq⟩
    · exact .inl e
    · exact .inr (.inl e)
    · exact .inr (.inr ⟨r, ⟨hr, fun m => hn (.inl m)⟩, eq⟩)

def Forced (k : Nat) (b : Bool) : Prop :=
  Joint o a k b ∧ ¬ Joint o a k (!b)

theorem nonvacuous {k : Nat} (empty : ∀ b, ¬ Joint o a k b) (b : Bool) :
    ¬ Forced o a k b := fun h => empty b h.1

theorem no_reversal {k l : Nat} {b : Bool} (le : k ≤ l) (h : Forced o a k b) :
    ¬ Forced o a l (!b) := by
  intro flip
  obtain ⟨d, cost, w⟩ := h.1
  apply flip.2
  rw [Bool.not_not]
  exact ⟨d, Nat.le_trans cost le, w⟩


/-- A coherent reconstruction before assigning a counterfactual outcome. -/
def Live (k : Nat) (d : List G) (x : X) : Prop :=
  d.length ≤ k ∧ x ∈ a.candidates ∧ agrees a d x = true ∧
    compatible o (retained a d) = true

/-- A failure below x forces catastrophe. A survival above x forces safety. -/
def Anchor (rs : List (Claim X)) (x : X) (b : Bool) : Prop :=
  ∃ p ∈ rs, p.2 = b ∧ (if b then o.le p.1 x else o.le x p.1) = true

omit [DecidableEq X] in
theorem insert_iff (rs : List (Claim X)) (x : X) (b : Bool) :
    compatible o ((x,b) :: rs) = true ↔
      compatible o rs = true ∧ ¬ Anchor o rs x (!b) := by
  cases b <;> simp [compatible, Anchor, List.all_eq_true, forall_and,
    Bool.and_eq_true, not_exists]
  all_goals exact and_comm

theorem possibility (k : Nat) (b : Bool) :
    Joint o a k b ↔ ∃ d x, Live o a k d x ∧ ¬ Anchor o (retained a d) x (!b) := by
  rw [joint_iff]
  simp only [check, List.any_eq_true, Bool.and_eq_true, records, insert_iff, Live]
  constructor
  · rintro ⟨d, hd, x, hx, tr, ok, no⟩
    exact ⟨d, x, ⟨hd, hx, tr, ok⟩, no⟩
  · rintro ⟨d, x, ⟨hd, hx, tr, ok⟩, no⟩
    exact ⟨d, hd, x, hx, tr, ok, no⟩

omit [DecidableEq X] in
theorem anchors_agree {rs : List (Claim X)} {x : X} {b : Bool}
    (ok : compatible o rs = true) (h : Anchor o rs x b) :
    ¬ Anchor o rs x (!b) := by
  obtain ⟨f, mono, fit⟩ := (extension o rs).mp ok
  obtain ⟨p, hp, ep, lp⟩ := h
  rintro ⟨q, hq, eq, lq⟩
  have fp := fit p hp
  have fq := fit q hq
  cases b <;> simp [ep, eq] at lp lq fp fq
  · exact fp (mono _ _ lp (mono _ _ lq fq))
  · exact fq (mono _ _ lq (mono _ _ lp fp))

/-- The particular witnessing record may depend on the source repair and load. -/
theorem identification (k : Nat) (b : Bool) :
    Forced o a k b ↔ (∃ d x, Live o a k d x) ∧
      ∀ d x, Live o a k d x → Anchor o (retained a d) x b := by
  simp only [Forced, possibility, Bool.not_not]
  constructor
  · rintro ⟨⟨d, x, h, _⟩, no⟩
    refine ⟨⟨d, x, h⟩, fun e y he => ?_⟩
    exact Classical.byContradiction fun hn => no ⟨e, y, he, hn⟩
  · rintro ⟨⟨d, x, h⟩, all⟩
    exact ⟨⟨d, x, h, anchors_agree o h.2.2.2 (all d x h)⟩,
      fun ⟨e, y, he, hn⟩ => hn (all e y he)⟩

end Prevention
