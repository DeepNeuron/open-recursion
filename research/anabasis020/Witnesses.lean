import Evolution

namespace Unobserved

inductive Site where | I | J | X | Y
  deriving DecidableEq
open Site

def seen : List Site := [J,I,X,X]

def alternate : Site → Site
  | I => J
  | _ => I

/-- No natural evolution can account for both departures from I.
    Yet for each moment a natural evolution agrees at that moment. -/
theorem jointOnly :
    (∀ f : Site → Site, orbit f I 4 ≠ seen) ∧
    (∀ i : Fin 4, ∃ f : Site → Site, (orbit f I 4)[i.val]? = seen[i.val]?) := by
  constructor
  · intro f h
    simp only [orbit, seen, List.cons.injEq] at h
    have bad := h.2.2.1
    rw [h.2.1,h.1] at bad
    contradiction
  · intro i
    have two : ∀ j : Fin 4,
        (orbit alternate I 4)[j.val]? = seen[j.val]? ∨
        (orbit (fun _ => X) I 4)[j.val]? = seen[j.val]? := by decide
    rcases two i with h|h
    · exact ⟨alternate,h⟩
    · exact ⟨fun _ => X,h⟩

/-- Under the pulse assumption, the same tail fixes the entire natural
    path. The histories agree again from step three onwards. -/
theorem reunion (f : Site → Site) (h : orbit f J 3 = [I,X,X]) :
    orbit f I 4 = [X,X,X,X] := by
  simp only [orbit,List.cons.injEq] at h
  rcases h with ⟨a,b,c,_⟩
  rw [a] at b c
  rw [b] at c
  simp only [orbit, b, c]

/-- The alternating observed path forces a no-effect answer under a pulse.
    A persistent switch from the identity law gives the same observed path
    and a different natural future. Neither world has an archive. -/
theorem missedEffect :
    orbit alternate I 4 = [J,I,J,I] ∧
    orbit (fun x => x) I 4 ≠ [J,I,J,I] ∧
    (∀ f : Site → Site, orbit f J 3 = [I,J,I] → orbit f I 4 = [J,I,J,I]) := by
  refine ⟨rfl, by decide, ?_⟩
  intro f h
  simp only [orbit,List.cons.injEq] at h
  have b := h.2.1
  rw [h.1] at b
  simp only [orbit,b,h.1]

end Unobserved

#print axioms Unobserved.jointOnly
#print axioms Unobserved.reunion
#print axioms Unobserved.missedEffect
