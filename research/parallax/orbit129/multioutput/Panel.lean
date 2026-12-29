import Std

namespace TwoOutputs

-- Equal expressions, distinct occurrences. Both outputs use the same rule.
variable (a b c : Nat) (h : b = c) (Y : Prop)
    (apply3 : ((a ≤ c) = (a ≤ b)) → ((a ≤ c) = (a ≤ b)) → ((a ≤ c) = (a ≤ b)) → Y)
include h apply3

theorem oak : Y ∧ Y := by
  have x := id (congrArg (fun t => a ≤ t) h.symm)
  have y := id (congrArg (fun t => a ≤ t) h.symm)
  have z := id (congrArg (fun t => a ≤ t) h.symm)
  have u := apply3 x y z
  have v := apply3 x y z
  exact ⟨u, v⟩

theorem ash : Y ∧ Y := by
  have x := id (congrArg (fun t => a ≤ t) h.symm)
  have y := id (congrArg (fun t => a ≤ t) h.symm)
  have z := id (congrArg (fun t => a ≤ t) h.symm)
  have u := apply3 x y z
  have v := apply3 x z y
  exact ⟨u, v⟩

theorem elm : Y ∧ Y := by
  have x := id (congrArg (fun t => a ≤ t) h.symm)
  have y := id (congrArg (fun t => a ≤ t) h.symm)
  have z := id (congrArg (fun t => a ≤ t) h.symm)
  have u := apply3 x y z
  have v := apply3 y x z
  exact ⟨u, v⟩

theorem fir : Y ∧ Y := by
  have x := id (congrArg (fun t => a ≤ t) h.symm)
  have y := id (congrArg (fun t => a ≤ t) h.symm)
  have z := id (congrArg (fun t => a ≤ t) h.symm)
  have u := apply3 x y z
  have v := apply3 y z x
  exact ⟨u, v⟩

theorem yew : Y ∧ Y := by
  have x := id (congrArg (fun t => a ≤ t) h.symm)
  have y := id (congrArg (fun t => a ≤ t) h.symm)
  have z := id (congrArg (fun t => a ≤ t) h.symm)
  have u := apply3 x y z
  have v := apply3 z x y
  exact ⟨u, v⟩

theorem bay : Y ∧ Y := by
  have x := id (congrArg (fun t => a ≤ t) h.symm)
  have y := id (congrArg (fun t => a ≤ t) h.symm)
  have z := id (congrArg (fun t => a ≤ t) h.symm)
  have u := apply3 x y z
  have v := apply3 z y x
  exact ⟨u, v⟩

theorem birch : Y ∧ Y := by
  have x := id (congrArg (fun t => a ≤ t) h.symm)
  have y := id (congrArg (fun t => a ≤ t) h.symm)
  have z := id (congrArg (fun t => a ≤ t) h.symm)
  have u := apply3 z y x
  have v := apply3 y x z
  exact ⟨u, v⟩

theorem twice : Y ∧ Y := by
  have x := id (congrArg (fun t => a ≤ t) h.symm)
  have y := id (congrArg (fun t => a ≤ t) h.symm)
  have z := id (congrArg (fun t => a ≤ t) h.symm)
  have u := apply3 x y z
  exact ⟨u, u⟩

end TwoOutputs

namespace Reentry
variable (P X Y : Prop) (p : P) (first : P → X) (bridge : X → X) (last : X → Y)
include p first bridge last

theorem chain : X ∧ Y := by
  have u := first p
  have t := bridge u
  have v := last t
  exact ⟨u, v⟩

end Reentry
