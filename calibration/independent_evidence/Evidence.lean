import Std
namespace Evidence
/-! Exact answer-only criterion for arbitrary families of possible faulty sets. -/
section
variable {S : Type}
def separates (allowed : (S → Prop) → Prop) (ask : S → Prop) : Prop :=
  ∀ f g, allowed f → allowed g → ∃ s, ask s ∧ ¬ f s ∧ ¬ g s

def possible (allowed : (S → Prop) → Prop) (ask : S → Prop)
    (report : S → Bool) (truth : Bool) :=
  ∃ f, allowed f ∧ ∀ s, ask s → ¬ f s → report s = truth

theorem criterion (allowed : (S → Prop) → Prop) (ask : S → Prop) :
    separates allowed ask ↔
    ∀ r t u, possible allowed ask r t → possible allowed ask r u → t = u := by
  classical
  constructor
  · rintro h r t u ⟨f,hf,ef⟩ ⟨g,hg,eg⟩
    obtain ⟨s,hs,a,b⟩ := h f g hf hg
    exact (ef s hs a).symm.trans (eg s hs b)
  · intro h f g hf hg
    apply Classical.byContradiction
    intro bad
    let r : S → Bool := fun s => if f s then true else false
    have a : possible allowed ask r false :=
      ⟨f, hf, fun s _ hn => by simp [r,hn]⟩
    have b : possible allowed ask r true := by
      refine ⟨g,hg,?_⟩
      intro s hs hn
      have fs : f s := by
        apply Classical.byContradiction
        intro hfs
        exact bad ⟨s,hs,hfs,hn⟩
      simp [r,fs]
    exact Bool.false_ne_true (h r false true a b)
end

abbrev Idx := Fin 4
abbrev Cut := Fin 3
abbrev Edge := Cut × Bool
abbrev Votes := Idx → Bool

-- The three ways to split four IDs into two pairs. True contains ID 0.
def side (c : Cut) (i : Idx) : Bool := i == 0 || i.val == c.val+1
def inside (p : Edge) (i : Idx) : Bool := side p.1 i == p.2
def answer (link : Option Edge) (q : Edge) : Bool := link == some q
def legal (v : Votes) (p : Option Edge) (t : Bool) : Prop :=
  ∀ i j, i ≠ j → v i ≠ t → v j ≠ t →
    ∃ edge, p = some edge ∧ inside edge i = true ∧ inside edge j = true

inductive Plan
  | done (y : Bool)
  | vote (i : Idx) (f : Bool → Plan)
  | audit (q : Edge) (f : Bool → Plan)

def depth : Plan → Nat
  | .done _ => 0
  | .vote _ f | .audit _ f => max (depth (f false)) (depth (f true)) + 1

def loss (expected got : Bool) : Nat := if expected = got then 0 else 1
def safe (v : Votes) (p : Option Edge) (t : Bool) : Nat → Plan → Prop
  | _, .done y => y = t
  | e, .vote i f => safe v p t e (f (v i))
  | e, .audit q f => ∀ b, loss (answer p q) b ≤ e →
      safe v p t (e - loss (answer p q) b) (f b)

def solves (e : Nat) (a : Plan) :=
  ∀ v p t, legal v p t → safe v p t e a

theorem branch (f : Bool → Plan) (b : Bool) :
    depth (f b) ≤ max (depth (f false)) (depth (f true)) := by
  cases b <;> omega

/-- Two opposing worlds with the very same votes. -/
theorem duel {v : Votes} {p q : Option Edge} {t u : Bool} (ne : t ≠ u)
    (a : Plan) (e g : Nat) (x : safe v p t e a) (y : safe v q u g a) :
    e + g + 1 ≤ depth a := by
  induction a generalizing e g with
  | done z => exact False.elim (ne (Eq.trans (Eq.symm x) y))
  | vote i f ih =>
    rw [depth]
    have lo := ih (v i) e g x y
    have := branch f (v i)
    omega
  | audit r f ih =>
    rw [depth]
    rw [safe] at x y
    by_cases z : e + g = 0
    · omega
    let b := if e = 0 then answer p r else answer q r
    have cost : loss (answer p r) b ≤ e ∧ loss (answer q r) b ≤ g ∧
        loss (answer p r) b + loss (answer q r) b ≤ 1 := by
      by_cases h : e = 0 <;> simp [b,h,loss] <;> split <;> omega
    have lo := ih b _ _ (x b cost.1) (y b cost.2.1)
    have := branch f b
    omega

/-- A third world shares the first world's link and the second world's truth.
A vote is also necessary, even if all future audits are free of error. -/
theorem triangle {v w : Votes} {p q : Option Edge} {t u : Bool} (ne : t ≠ u)
    (a : Plan) (e g : Nat) (x : safe v p t e a) (y : safe v q u g a)
    (z : safe w p u e a) : e + g + 2 ≤ depth a := by
  induction a generalizing e g with
  | done k => exact False.elim (ne (Eq.trans (Eq.symm x) y))
  | vote i f _ =>
    rw [depth]
    have lo := duel (v := v) (p := p) (q := q) ne (f (v i)) e g x y
    have := branch f (v i)
    omega
  | audit r f ih =>
    rw [depth]
    rw [safe] at x y z
    by_cases zero : e + g = 0
    · let b := answer p r
      have same : loss (answer p r) b ≤ e := by simp [b,loss]
      have h := x b same
      have k := z b same
      have nd : 1 ≤ depth (f b) := by
        generalize f b = child at h k ⊢
        cases child with
        | done j => exact False.elim (ne (Eq.trans (Eq.symm h) k))
        | _ => simp [depth]
      have := branch f b
      omega
    let b := if e = 0 then answer p r else answer q r
    have cost : loss (answer p r) b ≤ e ∧ loss (answer q r) b ≤ g ∧
        loss (answer p r) b + loss (answer q r) b ≤ 1 := by
      by_cases h : e = 0 <;> simp [b,h,loss] <;> split <;> omega
    have lo := ih b _ _ (x b cost.1) (y b cost.2.1) (z b cost.1)
    have := branch f b
    omega
end Evidence
