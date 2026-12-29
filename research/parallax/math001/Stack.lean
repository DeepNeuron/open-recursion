import Mathlib.Algebra.BigOperators.Group.Finset.Defs
import Mathlib.Algebra.BigOperators.Group.List.Basic
import Mathlib.GroupTheory.Perm.Basic

/-!
The part of the blue matching with bijective intermediate rows.
The stack is written top first. A frame carries the first permutation
and its marks. The payload carries the final permutation and second marks.
-/
namespace Butterfly.Stack
open Equiv
variable {X M : Type}

abbrev Data (X M : Type) := Perm X × (X → M)
abbrev Phase (F : Type) := Option (List F × Option F)

-- Reindex both parts of the payload by the same source permutation.
def rekey (v : Perm X) (d : Data X M) : Data X M :=
  (v.trans d.1, fun x => d.2 (v x))

@[simp] theorem back (v : Perm X) (d : Data X M) :
    rekey v.symm (rekey v d) = d := by
  ext x <;> simp [rekey]

-- Outer none is plain. Inner none is a layered state at rest.
abbrev Node (X M : Type) := Phase (Data X M) × Data X M

def blue : Node X M → Node X M
  | (none,d) => (some ([],none),d)
  | (some ([],none),d) => (none,d)
  | (some (f :: s,none),d) => (some (s,some f),rekey f.1 d)
  | (some (s,some f),d) => (some (f :: s,none),rekey f.1.symm d)

theorem reverse : Function.Involutive (blue (X := X) (M := M)) := by
  rintro ⟨_ | ⟨s, _ | f⟩,d⟩
  · rfl
  · cases s <;> simp [blue]
  · simp only [blue]
    simpa using (back f.1.symm d)

theorem free (a : Node X M) : blue a ≠ a := by
  rcases a with ⟨_ | ⟨s, _ | f⟩,d⟩
  · simp [blue]
  · cases s <;> simp [blue]
  · simp [blue]

variable [Fintype X]
def cost (w : M → ℕ) (d : Data X M) := ∑ x, w (d.2 x)
def load (w : M → ℕ) : Node X M → ℕ
  | (none,d) => cost w d
  | (some (s,f),d) => ((f.toList ++ s).map (cost w)).sum + cost w d

theorem preserve (w : M → ℕ) (a : Node X M) : load w (blue a) = load w a := by
  have inv (v : Perm X) (d : Data X M) : cost w (rekey v d) = cost w d :=
    Equiv.sum_comp v (fun x => w (d.2 x))
  rcases a with ⟨_ | ⟨s, _ | f⟩,d⟩
  · simp [blue,load]
  · cases s <;> simp [blue,load,inv]
  · simp [blue,load,inv]

end Butterfly.Stack
#print axioms Butterfly.Stack.reverse
#print axioms Butterfly.Stack.preserve

namespace Butterfly.Stack
open Equiv
variable {X M : Type}

def base : Phase (Data X M) → Perm X
  | some (_, some f) => f.1
  | _ => Equiv.refl X

def fits (ok : X → X → M → Prop) (u : X → X) (d : Data X M) :=
  ∀ x, ok (u x) (d.1 x) (d.2 x)

-- Any rowwise second-step condition, in particular coverage of agreements.
theorem transport (ok : X → X → M → Prop) (a : Node X M)
    (h : fits ok (base a.1) a.2) :
    fits ok (base (blue a).1) (blue a).2 := by
  rcases a with ⟨_ | ⟨s, _ | f⟩,d⟩
  · exact h
  · cases s with
    | nil => exact h
    | cons f s => exact fun x => h (f.1 x)
  · intro x
    simpa [blue,base,rekey] using h (f.1.symm x)

-- In the nonbijective branch the chosen pair depends only on u.
theorem collision [DecidableEq X] [Fintype X] (ok : X → X → M → Prop)
    (u : X → X) (i j : X) (hne : i ≠ j) (same : u i = u j)
    (w : M → ℕ) (d : Data X M) (h : fits ok u d) :
    let v := Equiv.swap i j
    fits ok u (rekey v d) ∧ rekey v d ≠ d ∧
      rekey v (rekey v d) = d ∧ cost w (rekey v d) = cost w d := by
  dsimp only
  refine ⟨?_,?_,?_,Equiv.sum_comp (Equiv.swap i j) (fun x => w (d.2 x))⟩
  · intro x
    have eq : u (Equiv.swap i j x) = u x := by
      by_cases a : x = i
      · simpa [a] using same.symm
      by_cases b : x = j
      · simpa [b] using same
      rw [Equiv.swap_apply_of_ne_of_ne a b]
    simpa [eq,rekey] using h (Equiv.swap i j x)
  · intro e
    have eq := congrArg (fun k : Data X M => k.1 i) e
    exact hne (d.1.injective (by simpa [rekey] using eq.symm))
  · simpa using back (Equiv.swap i j) d

end Butterfly.Stack
#print axioms Butterfly.Stack.free
#print axioms Butterfly.Stack.transport
#print axioms Butterfly.Stack.collision
