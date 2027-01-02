import Machines

namespace Invention
open Key

-- Exploratory controls. A merges starts 0 and 7. B merges starts 1 and 6.
def lossy : Controls
  | A => [0,8,3,4,6,1,6,0,3,9,10,11]
  | B => [7,4,2,8,1,5,4,1,7,9,10,11]

def finalLabel (w : Word) (s : Nat) :=
  labels.getD (w.foldl (fun k a => (lossy a).getD k 12) s) 3

theorem noSingle (a : Key) (tail : Word) :
    ∃ s, s < 12 ∧ finalLabel (a :: tail) s ≠ labels.getD s 3 := by
  have collision (x y : Nat) (hx : x < 12) (hy : y < 12)
      (diff : labels.getD x 3 ≠ labels.getD y 3)
      (merge : (lossy a).getD x 12 = (lossy a).getD y 12) :
      ∃ s, s < 12 ∧ finalLabel (a :: tail) s ≠ labels.getD s 3 := by
    have eq : finalLabel (a :: tail) x = finalLabel (a :: tail) y := by
      simp only [finalLabel, List.foldl_cons, merge]
    by_cases h : finalLabel (a :: tail) x = labels.getD x 3
    · exact ⟨y, hy, fun k => diff (h.symm.trans (eq.trans k))⟩
    · exact ⟨x, hx, h⟩
  cases a with
  | A => exact collision 0 7 (by decide) (by decide) (by decide) (by decide)
  | B => exact collision 1 6 (by decide) (by decide) (by decide) (by decide)

theorem lossySuite :
    common lossy [[A],[B]] = List.range 9 ∧
    common lossy [[A,A],[A,B],[B,A]] = [0,4,8] := by decide

#print axioms noSingle
#print axioms lossySuite
end Invention
