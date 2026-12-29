import Std
namespace Report

/-- True when the two sets of possible records are disjoint. -/
def separates {X : Type} (a b : X → Prop) := ¬ ∃ x, a x ∧ b x

def productSet {X R : Type} (x : X → Prop) (r : R → Prop) (pair : X × R) :=
  x pair.1 ∧ r pair.2

/-- Under rectangular supports every allowed answer can accompany every
    allowed report in each world. No probabilistic assumptions are used. -/
theorem rectangular {X R : Type} (a b : X → Prop) (s t : R → Prop) :
    separates (productSet a s) (productSet b t) ↔ separates a b ∨ separates s t := by
  constructor
  · intro noPair
    by_cases h : separates a b
    · exact Or.inl h
    · have shared : ∃ x, a x ∧ b x := Classical.byContradiction h
      obtain ⟨x,ax,bx⟩ := shared
      right
      rintro ⟨r,sr,tr⟩
      exact noPair ⟨(x,r),⟨ax,sr⟩,bx,tr⟩
  · rintro (hx | hr) ⟨⟨x,r⟩,⟨ax,sr⟩,bx,tr⟩
    · exact hx ⟨x,ax,bx⟩
    · exact hr ⟨r,sr,tr⟩

/-- A shared reporting rule using only the record cannot remove an
    ambiguity. It may be set-valued and must allow at least one response. -/
theorem shared_rule {X R : Type} (a b : X → Prop) (rule : X → R → Prop)
    (total : ∀ x, ∃ r, rule x r) :
    separates (fun z : X × R => a z.1 ∧ rule z.1 z.2)
              (fun z : X × R => b z.1 ∧ rule z.1 z.2) ↔ separates a b := by
  constructor
  · rintro h ⟨x,ax,bx⟩
    obtain ⟨r,ok⟩ := total x
    exact h ⟨(x,r),⟨ax,ok⟩,bx,ok⟩
  · rintro h ⟨⟨x,_⟩,⟨ax,_⟩,bx,_⟩
    exact h ⟨x,ax,bx⟩

/-- Both channels individually allow both bits. Agreement occurs only
    in one world. The joint observation distinguishes them perfectly. -/
def agrees (pair : Bool × Bool) := pair.1 = pair.2
def differs (pair : Bool × Bool) := pair.1 ≠ pair.2

theorem joint_only :
    (∀ x : Bool, (∃ y, agrees (x,y)) ∧ (∃ y, differs (x,y))) ∧
    (∀ y : Bool, (∃ x, agrees (x,y)) ∧ (∃ x, differs (x,y))) ∧
    separates agrees differs := by
  refine ⟨?_,?_,?_⟩
  · intro x
    exact ⟨⟨x,rfl⟩, ⟨!x, by cases x <;> simp [differs]⟩⟩
  · intro y
    exact ⟨⟨y,rfl⟩, ⟨!y, by cases y <;> simp [differs]⟩⟩
  · rintro ⟨z,same,ne⟩
    exact ne same

/-- Precisely where a reporting vocabulary must distinguish states.
    Only actions possible in both worlds require separation. -/
theorem conditional {X R : Type} (a b : X × R → Prop) :
    separates a b ↔ ∀ x, separates (fun r => a (x,r)) (fun r => b (x,r)) := by
  constructor
  · rintro sep x ⟨r,ha,hb⟩
    exact sep ⟨(x,r),ha,hb⟩
  · rintro h ⟨⟨x,r⟩,ha,hb⟩
    exact h x ⟨r,ha,hb⟩

/- A toy vocabulary with unknown orientation. The observation is the
   action and its accompanying word. The state itself is hidden. -/
def word (flip state act : Bool) := xor act (xor flip state)

theorem relabel (flip : Bool) (states actions : Nat → Bool) :
    (fun t => word flip (states t) (actions t)) =
      (fun t => word (!flip) (!(states t)) (actions t)) := by
  funext t
  cases flip <;> cases hs : states t <;> cases ha : actions t <;> decide

/-- A single labeled example decodes all later examples under a stable
    convention. If the convention reverses, the answer reverses too. -/
def decode (label exampleAct exampleWord act report : Bool) :=
  xor label (xor (xor exampleAct exampleWord) (xor act report))

theorem anchor (f g label x state y : Bool) :
    decode label x (word f label x) y (word g state y) =
      if f = g then state else !state := by
  cases f <;> cases g <;> cases label <;> cases x <;> cases state <;> cases y <;> decide

#print axioms conditional
#print axioms relabel
#print axioms anchor

#print axioms rectangular
#print axioms shared_rule
#print axioms joint_only
end Report
