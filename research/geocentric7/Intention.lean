import Std
namespace Intention

inductive Act where | info | fav | inferior
  deriving DecidableEq, Repr
open Act

def utility (a b d : Nat) : Act → Nat
  | info => 6*d*a
  | fav => 5*d*a+b
  | inferior => 4*d*a

def allowed (a b d : Nat) : Act → Prop
  | info => b ≤ d*a
  | fav => d*a ≤ b
  | inferior => False

theorem maximize (a b d : Nat) (pos : a+b > 0) (g : 0 < d) (c : Act) :
    (∀ x, utility a b d x ≤ utility a b d c) ↔ allowed a b d c := by
  have nz : d*a > 0 ∨ b > 0 := by
    by_cases h : a = 0
    · omega
    · exact Or.inl (Nat.mul_pos g (by omega))
  have shape (x : Act) : utility a b d x =
      match x with
      | info => 6*(d*a)
      | fav => 5*(d*a)+b
      | inferior => 4*(d*a) := by cases x <;> simp [utility,Nat.mul_assoc]
  constructor
  · intro all
    have i := all info
    have f := all fav
    cases c <;> simp only [shape, allowed] at i f ⊢ <;> omega
  · intro ok x
    cases c <;> cases x <;> simp only [shape, allowed] at ok ⊢ <;> omega

/-- A finite shared explanation is the intersection of closed constraints.
    Choosing differently at one common threshold need not reveal a change. -/
theorem tie (a b d : Nat) : allowed a b d info ∧ allowed a b d fav ↔ b = d*a :=
  ⟨fun h => Nat.le_antisymm h.1 h.2, fun h => ⟨Nat.le_of_eq h,Nat.le_of_eq h.symm⟩⟩

theorem separation (a b i j : Nat) (ha : a > 0) (lt : i < j) :
    ¬ (allowed a b i info ∧ allowed a b j fav) := by
  rintro ⟨x,y⟩
  exact Nat.not_le_of_gt (Nat.mul_lt_mul_of_pos_right lt ha) (Nat.le_trans y x)

def representative (a b : Nat) : Nat × Nat :=
  if a = 0 then (0,1) else if b = 0 then (1,0) else
  if b < a then (2,1) else if b = a then (1,1) else
  if b < 3*a then (1,2) else if b = 3*a then (1,3) else
  if b < 5*a then (1,4) else if b = 5*a then (1,5) else (1,6)

set_option maxHeartbeats 1500000 in
theorem exact_cells (a b d : Nat) (pos : a+b > 0) (g : d = 1 ∨ d = 3 ∨ d = 5)
    (c : Act) : allowed a b d c ↔
      allowed (representative a b).1 (representative a b).2 d c := by
  rcases g with rfl|rfl|rfl <;> cases c <;>
    simp [allowed,representative] <;> (repeat' split) <;> simp_all <;> omega

/-- A policy may vary with the entire earlier transcript. A transcript is
    possible if each response maximizes the current objective. -/
abbrev History := List Act
abbrev Motive := History → Nat × Nat
abbrev Experiment := History → Nat
def feasible (exp : Experiment) (w : Motive) (h : History) : History → Prop
  | [] => True
  | a::rest => allowed (w h).1 (w h).2 (exp h) a ∧ feasible exp w (a::h) rest

theorem same_transcripts (exp : Experiment) (u v : Motive)
    (same : ∀ h x, allowed (u h).1 (u h).2 (exp h) x ↔ allowed (v h).1 (v h).2 (exp h) x)
    (start xs : History) : feasible exp u start xs ↔ feasible exp v start xs := by
  induction xs generalizing start with
  | nil => rfl
  | cons x xs ih => simp only [feasible, same, ih]

/-- Even if the mixture changes after every observation, all positive
    integer stakes can leave it indistinguishable from information alone. -/
def moving : Motive := fun h => (h.length+2, h.length+1)

theorem hidden_evolution (exp : Experiment) (g : ∀ h, 1 ≤ exp h) (xs : History) :
    feasible exp moving [] xs ↔ feasible exp (fun _ => (1,0)) [] xs := by
  apply same_transcripts
  intro h x
  have h' : h.length+2 ≤ exp h * (h.length+2) := by
    simpa using Nat.mul_le_mul_right (h.length+2) (g h)
  have := g h
  cases x <;> simp [moving,allowed] <;> omega

theorem bounded_preference (exp : Experiment) (bound : Nat)
    (g : ∀ h, exp h ≤ bound) (xs : History) :
    feasible exp (fun _ => (1,bound+1)) [] xs ↔ feasible exp (fun _ => (0,1)) [] xs := by
  apply same_transcripts
  intro h x
  have := g h
  cases x <;> simp [allowed] <;> omega

#print axioms maximize
#print axioms tie
#print axioms separation
#print axioms exact_cells
#print axioms hidden_evolution
#print axioms bounded_preference
end Intention

namespace Intention
open Act

/-- Ignore layout here. A single ratio must explain all observed
    information and favorite choices. Ties are admitted in both directions. -/
def Fits (infoCosts favCosts : List Nat) : Prop :=
  ∃ a b : Nat, 0 < a+b ∧ (∀ d ∈ infoCosts, allowed a b d info) ∧
    (∀ d ∈ favCosts, allowed a b d fav)

theorem maxBound (xs : List Nat) (n : Nat) :
    xs.foldr max 0 ≤ n ↔ ∀ j ∈ xs, j ≤ n := by
  induction xs with
  | nil => simp
  | cons j xs ih => simp only [List.foldr_cons, List.forall_mem_cons, ← ih]; omega

/-- If a collection of non-dominated choices cannot be rationalized,
    two choices already establish that failure. -/
theorem pair_test (is fs : List Nat) : Fits is fs ↔ ∀ i ∈ is, ∀ f ∈ fs, f ≤ i := by
  constructor
  · rintro ⟨a,b,pos,hi,hf⟩ i iMem f fMem
    have x := hi i iMem
    have y := hf f fMem
    by_cases z : a = 0
    · simp [z,allowed] at x; omega
    · exact Nat.le_of_not_gt (fun gt => separation a b i f (by omega) gt ⟨x,y⟩)
  · intro h
    refine ⟨1, fs.foldr max 0, by omega, ?_, ?_⟩
    · intro i hi
      simpa [allowed] using (maxBound fs i).mpr (h i hi)
    · intro f hf
      simpa [allowed] using (maxBound fs _).mp (Nat.le_refl _) f hf

theorem singleton_info (i : Nat) : Fits [i] [] := (pair_test _ _).mpr (by simp)
theorem singleton_fav (f : Nat) : Fits [] [f] := (pair_test _ _).mpr (by simp)

#print axioms pair_test
#print axioms singleton_info
#print axioms singleton_fav
end Intention
