import Cycle

namespace Instrument

-- A finite adaptive protocol. Queries, answers and the returned value may
-- have arbitrary types. Fixing the random tape also covers randomized rules.
inductive Protocol (Q A R : Type) where
  | finish (result : R)
  | ask (query : Q) (next : A → Protocol Q A R)

variable {Q A R : Type}

def run (read : Q → A) : Protocol Q A R → R
  | .finish r => r
  | .ask q next => run read (next (read q))

theorem erased (x y : Q → A) (same : ∀ q, x q = y q) (p : Protocol Q A R) :
    run x p = run y p := by
  induction p with
  | finish => rfl
  | ask q next ih =>
    simp only [run, same q]
    exact ih (y q)

def power (u : Bool) : Int := sign u * sign u

theorem oldBlind {I : Type} (x y : I → Bool) (f : (I → Int) → Q → A)
    (p : Protocol Q A R) :
    run (f (fun i => power (x i))) p = run (f (fun i => power (y i))) p := by
  have eq : (fun i => power (x i)) = (fun i => power (y i)) := by
    funext i
    cases x i <;> cases y i <;> decide
  rw [eq]

-- A path inversion cannot be assigned uniquely to the source or instrument.
theorem signMimic (rest tap : Int) (phase : Bool) :
    rest + (-tap)*sign phase = rest + tap*sign (!phase) := by
  cases phase <;> simp [sign]

theorem globalSign (a : Int) : (-a).natAbs = a.natAbs := by omega

-- Flip just one beam. Its coefficient is in [-1,1] at every port.
-- The midpoint of the two magnitude vectors is within one unit of both.
-- The result holds even for an arbitrary number of such ports.
variable {P : Type}

theorem boundedChange (a b : Int) (lo : -1 ≤ b) (hi : b ≤ 1) :
    (a+b).natAbs ≤ (a-b).natAbs + 2 ∧ (a-b).natAbs ≤ (a+b).natAbs + 2 := by
  omega

theorem fullCollision (rest tap : P → Int)
    (bound : ∀ i, -1 ≤ tap i ∧ tap i ≤ 1) :
    ∃ z, Fits (fun i => (rest i + tap i).natAbs) 2 z ∧
         Fits (fun i => (rest i - tap i).natAbs) 2 z := by
  refine ⟨fun i => (rest i + tap i).natAbs + (rest i - tap i).natAbs, ?_, ?_⟩
  all_goals
    intro i
    have := boundedChange (rest i) (tap i) (bound i).1 (bound i).2
    dsimp
    omega

#print axioms erased
#print axioms oldBlind
#print axioms signMimic
#print axioms globalSign
#print axioms boundedChange
#print axioms fullCollision
end Instrument
