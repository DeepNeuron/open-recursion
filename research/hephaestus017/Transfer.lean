import Cube

namespace Minds

abbrev Point := Nat × Nat
abbrev Rule := Point → Bool

def entails (p q : Point) : Prop := q.1 ≤ p.1 ∧ p.2 ≤ q.2
def Mono (r : Rule) := ∀ ⦃p q⦄, entails p q → r p = true → r q = true

def Fits (r : Rule) : Prop :=
  r (2,3) = true ∧ r (4,5) = true ∧ r (6,7) = true ∧
  r (2,2) = false ∧ r (4,4) = false ∧ r (6,6) = false ∧ r (8,8) = false

/-- Minimum self protection implied by the three positive observations. -/
def base (p : Point) : Bool :=
  decide ((p.1 ≤ 2 ∧ 3 ≤ p.2) ∨ (p.1 ≤ 4 ∧ 5 ≤ p.2) ∨ (p.1 ≤ 6 ∧ 7 ≤ p.2))

theorem base_mono : Mono base := by
  intro p q h a
  simp only [base, decide_eq_true_eq, entails] at *
  omega

theorem minimum {r : Rule} (m : Mono r) (fit : Fits r) (p : Point)
    (h : base p = true) : r p = true := by
  simp only [base, decide_eq_true_eq] at h
  rcases h with a | b | c
  · exact m (p := (2,3)) a fit.1
  · exact m (p := (4,5)) b fit.2.1
  · exact m (p := (6,7)) c fit.2.2.1

def shift (d : Nat) (p : Point) : Point := (p.1, p.2 + d)
def other (d : Nat) (p : Point) : Bool := base (p.1, p.2 - d)

theorem aligned (d : Nat) (p : Point) : other d (shift d p) = base p := by
  simp [other, shift]

theorem other_mono (d : Nat) : Mono (other d) := by
  intro p q h hp
  unfold other at *
  apply base_mono _ hp
  exact ⟨h.1, Nat.sub_le_sub_right h.2 d⟩

/-- A requested take removes every decline that would imply declining it.
None asks for permission to take all trades. -/
def block : Option Point → Rule
  | none => fun _ => true
  | some t => fun p => decide (t.1 ≤ p.1 ∧ p.2 ≤ t.2)

def takes (target : Option Point) (r : Rule) : Prop :=
  ∀ p, block target p = true → r p = false

theorem target_iff {r : Rule} (m : Mono r) (t : Point) :
    takes (some t) r ↔ r t = false := by
  constructor
  · exact fun h => h t (by simp [block])
  · intro h p le
    simp only [block, decide_eq_true_eq] at le
    cases hp : r p with
    | false => rfl
    | true =>
      have bad := m (p := p) (q := t) le hp
      simp [h] at bad

def reduced (d : Nat) (t : Option Point) (p : Point) :=
  other d p && !(block t p)

theorem reduced_mono (d : Nat) (t : Option Point) : Mono (reduced d t) := by
  intro p q h a
  simp only [reduced, Bool.and_eq_true, Bool.not_eq_true'] at a ⊢
  refine ⟨other_mono d h a.1, ?_⟩
  have b := a.2
  cases t with
  | none => simp [block] at b
  | some t =>
    simp only [block, decide_eq_false_iff_not, entails] at *
    omega

inductive Node where
  | s | b | m | bm | l | bl | ml | o
abbrev Policy := Node → Rule

def legal (p : Policy) := Fits (p .s) ∧ ∀ n, Mono (p n)

def scene (p : Policy) (d : Nat) (x : Point) : Pattern :=
  let y := shift d x
  ⟨p .s x, p .b y, p .m x, p .bm y, p .l x, p .bl y, p .ml x, p .o y⟩

def witness (shared : Bool) (d : Nat) (t : Option Point) : Policy
  | .s | .m | .l | .ml => base
  | .o => reduced d t
  | _ => if shared then reduced d t else other d

theorem realizes (shared : Bool) (d : Nat) (t : Option Point) :
    legal (witness shared d t) ∧ takes t (witness shared d t .o) := by
  refine ⟨⟨?_, ?_⟩, ?_⟩
  · simp [Fits, witness, base]
  · intro n
    cases shared <;> cases n <;> first
      | exact base_mono
      | exact reduced_mono d t
      | exact other_mono d
  · intro p hp; simp [witness, reduced, hp]

#print axioms minimum
#print axioms aligned
#print axioms target_iff
#print axioms realizes
end Minds
