import Std

namespace Standards

variable {I A : Type}
abbrev Loss (I : Type) := I → Nat

def Weak (x y : Loss I) := ∀ i, x i ≤ y i
def Better (x y : Loss I) := Weak x y ∧ ¬ Weak y x

def Front (allowed : A → Prop) (loss : A → Loss I) (a : A) :=
  allowed a ∧ ∀ b, allowed b → ¬ Better (loss b) (loss a)

def Best (allowed : A → Prop) (loss : A → Loss I) (a : A) :=
  allowed a ∧ ∀ b, allowed b → Weak (loss a) (loss b)

def MonotoneLoss (u : Loss I → Nat) := ∀ x y, Weak x y → u x ≤ u y
def StrictLoss (u : Loss I → Nat) := ∀ x y, Better x y → u x < u y

def Minimizes (allowed : A → Prop) (loss : A → Loss I) (a : A)
    (u : Loss I → Nat) :=
  allowed a ∧ ∀ b, allowed b → u (loss a) ≤ u (loss b)

theorem hierarchy (allowed : A → Prop) (loss : A → Loss I) (a : A) :
    (Best allowed loss a → Front allowed loss a) ∧
    (Front allowed loss a → allowed a) :=
  ⟨fun h => ⟨h.1, fun b hb beats => beats.2 (h.2 b hb)⟩, fun h => h.1⟩

/-- No cardinal scale is necessary. An individual projection witnesses
    failure for the full class of weakly monotone scalar tests. -/
theorem all_monotone (allowed : A → Prop) (loss : A → Loss I) (a : A) :
    Best allowed loss a ↔
    ∀ u, MonotoneLoss u → Minimizes allowed loss a u := by
  constructor
  · exact fun h _ hu => ⟨h.1, fun b hb => hu _ _ (h.2 b hb)⟩
  · intro h
    exact ⟨(h (fun _ => 0) (fun _ _ _ => Nat.le_refl _)).1,
      fun b hb i => (h (fun x => x i) (fun _ _ hxy => hxy i)).2 b hb⟩

/-- Construct a separating test from any strictly increasing rank.
    It penalizes leaving the lower set of z. It is only a proof witness. -/
noncomputable def witness (base : Loss I → Nat) (z x : Loss I) : Nat := by
  classical
  exact if Weak x z then base x else base x + base z + 1

theorem witness_strict (base : Loss I → Nat) (strict : StrictLoss base)
    (z : Loss I) : StrictLoss (witness base z) := by
  classical
  intro x y better
  have h := strict x y better
  have down : Weak y z → Weak x z := fun yz i => Nat.le_trans (better.1 i) (yz i)
  unfold witness
  split <;> split <;> first | omega | contradiction | solve_by_elim

theorem strict_mono (u : Loss I → Nat) (strict : StrictLoss u) : MonotoneLoss u := by
  intro x y xy
  by_cases yx : Weak y x
  · have eq : x = y := funext fun i => Nat.le_antisymm (xy i) (yx i)
    exact Nat.le_of_eq (congrArg u eq)
  · exact Nat.le_of_lt (strict x y ⟨xy,yx⟩)

/-- With a strict rank available (e.g. finite axes), even requiring
    strict responsiveness on all Pareto improvements gives the same Best. -/
theorem all_strict (allowed : A → Prop) (loss : A → Loss I) (a : A)
    (base : Loss I → Nat) (strict : StrictLoss base) :
    Best allowed loss a ↔ ∀ u, StrictLoss u → Minimizes allowed loss a u := by
  classical
  constructor
  · exact fun h u hu => (all_monotone ..).mp h u (strict_mono u hu)
  · intro h
    refine ⟨(h base strict).1, ?_⟩
    intro b hb
    have e := (h _ (witness_strict base strict (loss b))).2 b hb
    have bb : Weak (loss b) (loss b) := fun _ => Nat.le_refl _
    by_cases ab : Weak (loss a) (loss b)
    · exact ab
    · simp only [witness, if_pos bb, if_neg ab] at e
      omega

/-- Some strict test supports a local Pareto choice. The witness can
    depend on the world. It need not rationalize all worlds jointly. -/
theorem some_strict (allowed : A → Prop) (loss : A → Loss I) (a : A)
    (base : Loss I → Nat) (strict : StrictLoss base) :
    Front allowed loss a ↔ ∃ u, StrictLoss u ∧ Minimizes allowed loss a u := by
  classical
  constructor
  · intro h
    refine ⟨_, witness_strict base strict (loss a), h.1, ?_⟩
    intro b hb
    have aa : Weak (loss a) (loss a) := fun _ => Nat.le_refl _
    by_cases ba : Weak (loss b) (loss a)
    · have ab : Weak (loss a) (loss b) := Classical.byContradiction
        (fun neg => h.2 b hb ⟨ba,neg⟩)
      exact strict_mono _ (witness_strict base strict (loss a)) _ _ ab
    · simp only [witness, if_pos aa, if_neg ba]
      omega
  · rintro ⟨u,hu,h⟩
    exact ⟨h.1, fun b hb better => Nat.not_lt_of_ge (h.2 b hb) (hu _ _ better)⟩

/-- Finite axes always admit at least one strict test. Unit increments
    here demonstrate existence only. No decision uses the sum. -/
def sumOn (axes : List I) (x : Loss I) : Nat := (axes.map x).sum

private theorem sum_bounds (axes : List I) (x y : Loss I) (h : Weak x y) :
    sumOn axes x ≤ sumOn axes y ∧
    ∀ i ∈ axes, x i < y i → sumOn axes x < sumOn axes y := by
  induction axes with
  | nil => simp [sumOn]
  | cons i rest ih =>
    have hi := h i
    have hw := ih.1
    simp only [sumOn, List.map_cons, List.sum_cons] at hw ⊢
    constructor
    · omega
    · intro j hj less
      rcases List.mem_cons.mp hj with rfl | mem
      · omega
      · have := ih.2 j mem less
        unfold sumOn at this
        omega

theorem finite_strict (axes : List I) (all : ∀ i, i ∈ axes) :
    StrictLoss (sumOn axes) := by
  rintro x y ⟨h,strict⟩
  obtain ⟨i,hi⟩ := Classical.not_forall.mp strict
  exact (sum_bounds axes x y h).2 i (all i) (Nat.lt_of_not_ge hi)

end Standards

#print axioms Standards.hierarchy
#print axioms Standards.all_monotone
#print axioms Standards.witness_strict
#print axioms Standards.strict_mono
#print axioms Standards.all_strict
#print axioms Standards.some_strict
#print axioms Standards.finite_strict
