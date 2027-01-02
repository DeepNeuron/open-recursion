import Linkage

namespace Trust

def even (f : Table) :=
  f false false false false + f false false true true +
  f false true false true + f false true true false +
  f true false false true + f true false true false +
  f true true false false + f true true true true

def size (f : Table) := even f + odd f
def Valid (f : Table) := ∀ a b c d, 0 ≤ f a b c d

theorem nonnegative (f : Table) (hf : Valid f) : 0 ≤ odd f ∧ 0 ≤ even f := by
  unfold odd even
  constructor <;> repeat' first | apply Int.add_nonneg | exact hf _ _ _ _

theorem sameSize (f g : Table) (h : Triples f = Triples g) : size f = size g := by
  have eq (a b c : Bool) : Triples f 3 a b c = Triples g 3 a b c := by rw [h]
  have h1 := eq false false false
  have h2 := eq false false true
  have h3 := eq false true false
  have h4 := eq false true true
  have h5 := eq true false false
  have h6 := eq true false true
  have h7 := eq true true false
  have h8 := eq true true true
  simp only [Triples, size, even, odd] at *
  omega

-- A one-case difference in the joint-only cell consumes at least eight cases.
theorem width (f g : Table) (h : Triples f = Triples g) (a : Valid f) (b : Valid g) :
    8 * (joint f - joint g).natAbs ≤ size f := by
  have eq := sameSize f g h
  have x := nonnegative f a
  have y := nonnegative g b
  have z := stride f g h
  unfold size at *
  omega

theorem underEight (f g : Table) (h : Triples f = Triples g) (a : Valid f)
    (b : Valid g) (small : size f < 8) : f = g := by
  have w := width f g h a b
  have jump := stride f g h
  apply smallError f g h (odd f) <;> omega

theorem firstAmbiguity :
    Valid (stripe true) ∧ Valid (stripe false) ∧
    size (stripe true) = 8 ∧ size (stripe false) = 8 ∧ stripe true ≠ stripe false := by
  refine ⟨?_, ?_, by decide, by decide, ?_⟩
  · intros a b c d
    unfold stripe
    split <;> decide
  · intros a b c d
    unfold stripe
    split <;> decide
  · intro e
    have h := congrArg joint e
    have := oppositeVerdicts
    omega

#print axioms nonnegative
#print axioms sameSize
#print axioms width
#print axioms underEight
#print axioms firstAmbiguity
end Trust
