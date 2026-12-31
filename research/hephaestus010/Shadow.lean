import Std

namespace Shadow

-- A finite adaptive experiment. Each branch sees one response and
-- chooses the next experiment. Fix all exogenous randomness in advance.
inductive Plan where
  | stop
  | ask (input : Nat) (next : Nat → Plan)

abbrev Reply := Nat → Nat → Nat

def run (f : Reply) (t : Nat) : Plan → List Nat
  | .stop => []
  | .ask x k =>
    let y := f t x
    y :: run f (t+1) (k y)

-- The shadow machine appends each input to an inaccessible register.
def logRun (f : Reply) (t : Nat) (log : List Nat) : Plan → List Nat × List Nat
  | .stop => ([], log)
  | .ask x k =>
    let y := f t x
    let rest := logRun f (t+1) (x :: log) (k y)
    (y :: rest.1, rest.2)

theorem invisible (f : Reply) (p : Plan) (t : Nat) (log : List Nat) :
    (logRun f t log p).1 = run f t p ∧
    (logRun f t log p).2.length = (run f t p).length + log.length := by
  induction p generalizing t log with
  | stop => simp [run, logRun]
  | ask x k ih =>
    obtain ⟨h, e⟩ := ih (f t x) (t+1) (x :: log)
    simp only [logRun, run, h, e, List.length_cons]
    exact ⟨trivial, by omega⟩

end Shadow

#print axioms Shadow.invisible
