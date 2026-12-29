import Std
/- Supplementary result. X can consist of world/rival pairs or mandatory
   gate checks. forces x y must be justified independently of selection. -/
namespace Compression
variable {X : Type}

def Closed (forces : X → X → Prop) (bad : X → Prop) :=
  ∀ x y, forces x y → bad x → bad y

/-- Exact for the full class of upward-closed blocker sets. A known
    implication can replace a direct check. Necessity uses the principal
    upward closure of a missed cell. -/
theorem enough_iff (forces : X → X → Prop)
    (refl : ∀ x, forces x x)
    (trans : ∀ x y z, forces x y → forces y z → forces x z)
    (checked : X → Prop) :
    (∀ bad, Closed forces bad → (∀ y, checked y → ¬ bad y) → ∀ x, ¬ bad x)
      ↔ ∀ x, ∃ y, checked y ∧ forces x y := by
  constructor
  · intro certify x
    apply Classical.byContradiction
    intro miss
    have closed : Closed forces (forces x) :=
      fun y z yz xy => trans x y z xy yz
    exact certify (forces x) closed (fun y seen xy => miss ⟨y,seen,xy⟩) x (refl x)
  · rintro covers bad closed clean x hx
    obtain ⟨y,hy,xy⟩ := covers x
    exact clean y hy (closed x y xy hx)

/-- A mandatory comparison can be inferred from a more informative one
    only in the direction where a failure propagates. -/
theorem direction :
    let forces := fun x y : Bool => x = false ∨ y = true
    (∀ x, ∃ y, y = true ∧ forces x y) ∧
    ¬ (∀ x, ∃ y, y = false ∧ forces x y) := by decide

/-- Unsupported implications erase real counterexamples. -/
theorem false_proxy :
    let bad := fun x : Bool => x = false
    (∀ x : Bool, ∃ y : Bool, y = true ∧ (x = false ∨ y = true)) ∧
    ¬ bad true ∧ bad false ∧ ¬ Closed (fun x y => x = false ∨ y = true) bad := by
  dsimp [Closed]
  decide
end Compression
#print axioms Compression.enough_iff
#print axioms Compression.direction
#print axioms Compression.false_proxy
