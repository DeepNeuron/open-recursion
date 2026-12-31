import Obstruction

namespace Boundary
open Obstruction

-- Even the entire final word plus a noiseless compressed tag must suffice.
-- A detector must accept clean pairs and never accept B on a faulty A.
-- These are only two of its obligations.
variable {Tag : Type}

theorem necessary (gs : List Gate) (f : Site → Tag)
    (dec : Tag → Word → Option Bool)
    (cleanB : ∀ a k b : Site, k ≠ a → col b = col a ^^^ col k →
      dec (f b) (run gs (two a k)) = some true)
    (safeA : ∀ a z, Possible gs (one a) z → dec (f a) z ≠ some true) :
    ∀ a b, f a = f b → a = b := by
  intro a b he
  apply Classical.byContradiction
  intro ne
  obtain ⟨k, _, hka, hs⟩ := third b a (Ne.symm ne)
  have sim : Possible gs (one a) (run gs (two a k)) := by
    apply simulate gs _ _ k
    intro i hi
    simp [one, two, hi]
  apply safeA a _ sim
  rw [he]
  exact cleanB a k b hka hs

-- If a bit changes before the tag is formed, all downstream computation
-- sees a legitimate clean pair. No choice of tag can prevent this alias.
theorem upstream (gs : List Gate) (f : Site → Tag)
    (dec : Tag → Word → Option Bool)
    (cleanB : ∀ a k b : Site, k ≠ a → col b = col a ^^^ col k →
      dec (f b) (run gs (two a k)) = some true) :
    near (one 0) (two 0 1) 1 ∧ dec (f 2) (run gs (two 0 1)) = some true := by
  constructor
  · intro i hi
    simp [one, two, hi]
  · exact cleanB 0 1 2 (by decide) (by decide)

#print axioms necessary
#print axioms upstream
end Boundary
