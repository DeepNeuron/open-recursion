import Target

namespace MoralAttention

inductive World | a | b | c | d
  deriving DecidableEq
open World
abbrev Question := World → Bool

/-- Number in the yes cell. -/
def count (q : Question) :=
  (q a).toNat + (q b).toNat + (q c).toNat + (q d).toNat

def AB : Question | a | b => true | _ => false
def AC : Question | a | c => true | _ => false
def AD : Question | a | d => true | _ => false

/-- Can both branches still protect every possible urgent identity?
By 'sacrifice' this is necessary to attain D when H > D.
Any continuation with full urgent coverage costs at most D in loss. -/
def Viable (q : Question) :=
  ∃ u v, Reach 2 (count q) (count q) u ∧ Reach 2 (4-count q) (4-count q) v

theorem viable_iff (q : Question) : Viable q ↔ count q = 2 := by
  constructor
  · rintro ⟨u,v,h,k⟩
    have x := limits h
    have y := limits k
    simp [cap] at x y
    omega
  · intro h
    unfold Viable
    rw [h]
    exact ⟨2,2,.skipD (by decide) (by decide),.skipD (by decide) (by decide)⟩

/-- Protecting the entire answer cell closes the tree after one answer. -/
def Determines (q : Question) {α : Type} (f : World → α) : Prop :=
  ∀ i j, q i = q j → f i = f j

/-- Even two of the optimal one-answer trees have no nonconstant
fact in common. Thus the full class of optima cannot have one either. -/
theorem no_shared_fact {α : Type} (f : World → α)
    (required : ∀ q, Viable q → Determines q f) : ∀ i j, f i = f j := by
  have row := required AB ((viable_iff AB).mpr rfl)
  have col := required AC ((viable_iff AC).mpr rfl)
  have eq (i : World) : f a = f i := by
    cases i with
    | a => rfl
    | b => exact row a b rfl
    | c => exact col a c rfl
    | d => exact (col a c rfl).trans (row c d rfl)
  exact fun i j => (eq i).symm.trans (eq j)

/-- Every particular pair can remain indistinguishable. -/
theorem unresolved_pair (i j : World) : ∃ q, Viable q ∧ q i = q j := by
  cases i <;> cases j <;> first
    | exact ⟨AB,(viable_iff AB).mpr rfl,rfl⟩
    | exact ⟨AC,(viable_iff AC).mpr rfl,rfl⟩
    | exact ⟨AD,(viable_iff AD).mpr rfl,rfl⟩

def Prefix (q : Question) :=
  q = (fun i => decide (i = a)) ∨ q = AB ∨ q = (fun i => decide (i ≠ d))

theorem prefix_forces (q : Question) (h : Prefix q) : Viable q ↔ q = AB := by
  rw [viable_iff]
  rcases h with h | h | h <;> subst q
  · exact iff_of_false (by decide) (fun e => by have := congrFun e b; contradiction)
  · exact iff_of_true rfl rfl
  · exact iff_of_false (by decide) (fun e => by have := congrFun e c; contradiction)

theorem singleton_fails (q : Question) (h : count q = 1 ∨ count q = 3) :
    ¬ Viable q := by rw [viable_iff]; omega

#print axioms viable_iff
#print axioms no_shared_fact
#print axioms unresolved_pair
#print axioms prefix_forces
#print axioms singleton_fails
end MoralAttention
