import Std

namespace Extended

abbrev State (S : Type) := S → Bool
abbrev Policy (S : Type) := State S → Bool
abbrev Route (S : Type) := Bool → S → Bool
variable {S : Type}

/-- Original values in the protected region force the action, independently
    of all overwrites elsewhere. The region must work for both past bits. -/
def protects (f : Policy S) (k : S → Prop) : Prop :=
  ∀ (g : Bool) x, (∀ i, k i → x i = g) → f x = g

theorem cutCriterion (f : Policy S) (k : S → Prop) :
    protects f k ↔ ∀ (g : Bool) x, f x ≠ g → ∃ i, k i ∧ x i ≠ g := by
  constructor
  · intro h g x fail
    apply Classical.byContradiction
    intro none
    exact fail (h g x fun i hi => Classical.byContradiction fun ne => none ⟨i,hi,ne⟩)
  · intro hit g x fixed
    apply Classical.byContradiction
    intro fail
    obtain ⟨i,hi,ne⟩ := hit g x fail
    exact ne (fixed i hi)

theorem enlarge {f : Policy S} {k l : S → Prop} (ok : protects f k)
    (sub : ∀ i, k i → l i) : protects f l :=
  fun g x hl => ok g x fun i hi => hl i (sub i hi)

def mandatory (f : Policy S) (i : S) : Prop :=
  ∀ k, protects f k → k i

def intact (f : Policy S) : Prop := ∀ g, f (fun _ => g) = g

def flip [DecidableEq S] (g : Bool) (i : S) : State S :=
  fun j => if j = i then !g else g

/-- A single flip identifies mandatory sites exactly. It need not reveal
    every site consulted on an intact execution. -/
theorem singleFlip [DecidableEq S] (f : Policy S) (ok : intact f) (i : S) :
    mandatory f i ↔ ∃ g, f (flip g i) ≠ g := by
  constructor
  · intro needed
    apply Classical.byContradiction
    intro no
    apply needed (fun j => j ≠ i) _ rfl
    intro g x fixed
    by_cases eq : x i = g
    · have same : x = fun _ => g := by
        funext j
        by_cases ji : j = i
        · exact ji.symm ▸ eq
        · exact fixed j ji
      rw [same, ok]
    · have diff : x = flip g i := by
        funext j
        by_cases ji : j = i
        · subst j
          simp [flip]
          cases h : x i <;> cases h' : g <;> simp_all
        · simp [flip, ji, fixed j ji]
      exact Classical.byContradiction fun ne => no ⟨g, diff ▸ ne⟩
  · rintro ⟨g,fail⟩ k good
    apply Classical.byContradiction
    intro absent
    apply fail
    apply good
    intro j hj
    have ne : j ≠ i := by rintro rfl; contradiction
    simp [flip, ne]

theorem outsideRequired (f : Policy S) (external : S → Prop) :
    (∀ k, protects f k → ∃ i, k i ∧ external i) ↔
      ¬protects f (fun i => ¬external i) := by
  constructor
  · intro all internal
    obtain ⟨_,hin,hout⟩ := all _ internal
    exact hin hout
  · intro need k ok
    apply Classical.byContradiction
    intro absent
    exact need (enlarge ok fun i hi he => absent ⟨i,hi,he⟩)

/-- One measurement is the excess latency for one goal at one site. -/
def faithful (r : Route S) (time : Bool → S → Nat) : Prop :=
  ∀ g i, time g i = if r g i then 1 else 0

def agrees (r : Route S) (time : Bool → S → Nat) (asked : Bool → S → Prop) :=
  ∀ g i, asked g i → time g i = if r g i then 1 else 0

def separates (possible : Route S → Prop) (asked : Bool → S → Prop) :=
  ∀ a b, possible a → possible b → (∀ g i, asked g i → a g i = b g i) → a = b

theorem timedIdentification (possible : Route S → Prop) (asked : Bool → S → Prop) :
    separates possible asked ↔
    ∀ r time, possible r → faithful r time →
      ∀ candidate, possible candidate → agrees candidate time asked → r = candidate := by
  constructor
  · intro sep r time hr truth c hc obs
    apply sep r c hr hc
    intro g i hi
    have eq := (truth g i).symm.trans (obs g i hi)
    cases h : r g i <;> cases k : c g i <;> simp_all only [h, k, Bool.false_eq_true,
      if_true, if_false, Nat.zero_ne_one, Nat.one_ne_zero]
  · intro recover a b ha hb eq
    exact recover a (fun g i => if a g i then 1 else 0) ha (fun _ _ => rfl) b hb
      (fun g i hi => by simp only [eq g i hi])

end Extended

#print axioms Extended.cutCriterion
#print axioms Extended.singleFlip
#print axioms Extended.outsideRequired
#print axioms Extended.timedIdentification
