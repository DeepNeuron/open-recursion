import Std

namespace ValueTraces

/-- True denotes selecting X. A dominant bundled difference or mandate
    can override preference for the feature. -/
inductive Menu where
  | justX | justY | both

def useX (target : Bool) (menu : Menu) (mandate bonus : Option Bool) : Bool :=
  match menu with
  | .justX => true
  | .justY => false
  | .both => mandate.getD (bonus.getD target)

def trace (used preserved mimic : Bool) := (used && preserved) || mimic

theorem matched (target : Bool) : useX target .both none none = target := rfl

theorem residue (target : Bool) :
    trace (useX target .justX none none) true false =
      trace (useX target .justY none none) false true ∧
    trace (useX target .justX none none) false false =
      trace (useX target .justY none none) true false := by
  exact ⟨rfl,rfl⟩

/-- Any number of episodes can fail to identify the preference, even
    if every recorded instance of use was genuine. -/
theorem repeated (n : Nat) (target : Bool) :
    List.replicate n (useX target .justX none none) =
    List.replicate n (useX (!target) .justX none none) ∧
    List.replicate n (useX target .both (some true) none) =
    List.replicate n (useX (!target) .both (some true) none) ∧
    List.replicate n (useX target .both none (some true)) =
    List.replicate n (useX (!target) .both none (some true)) := by
  exact ⟨rfl,rfl,rfl⟩

/-- The unrealized future has to have been possible. Under the matched
    choice rule, a verified refusal carries opposite directional evidence. -/
theorem refusal (target : Bool) :
    useX target .both none none = false ↔ target = false := Iff.rfl

/-- Rank triples [X,A,Y], lower number preferred. The pooled comparisons
    say X beats A and A beats Y. Both actors prefer Y to X. -/
theorem pooling :
    ∃ x₁ a₁ y₁ x₂ a₂ y₂ : Nat,
      x₁ < a₁ ∧ a₂ < y₂ ∧ y₁ < x₁ ∧ y₂ < x₂ := by
  exact ⟨1,2,0,2,0,1,by decide⟩

/-- Support of the three possible chains is {g,h}, {g,k}, {h,k}.
    Losing any one group still leaves a chain. -/
def remains (g h k : Bool) := (g && h) || (g && k) || (h && k)

theorem overlap (g h k : Bool) :
    remains g h k = true ↔ 2 ≤ g.toNat + h.toNat + k.toNat := by
  cases g <;> cases h <;> cases k <;> decide

end ValueTraces
