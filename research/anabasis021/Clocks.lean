import Std

namespace HiddenTime

inductive Clock where | age | external
  deriving DecidableEq
open Clock

variable {S : Type}

def readAt (c : Clock) (f : S → Nat → S) (x : S) (a t : Nat) : S :=
  match c with
  | age => f x a
  | external => f x t

theorem aligned (c : Clock) (f : S → Nat → S) (x : S) (n : Nat) :
    readAt c f x n n = f x n := by
  cases c <;> rfl

/-- Even the entire synchronous function cannot locate its clock. -/
theorem noAlignedDecoder (f : S → Nat → S) :
    ¬ ∃ decode : (S → Nat → S) → Clock,
        ∀ c, decode (fun x n => readAt c f x n n) = c := by
  rintro ⟨decode,h⟩
  have ha : decode f = age := h age
  have ht : decode f = external := h external
  exact Clock.noConfusion (ha.symm.trans ht)

/-- The contrast itself refutes a complete time-independent site state. -/
theorem missingState {H : Type} (next : S → H → S) (x : S) (h k : H)
    (diff : next x h ≠ next x k) : h ≠ k := by
  intro e
  exact diff (congrArg (next x) e)

/-- A discriminating delay requires only two contrasting aligned readings.
    No period bound or knowledge of the remaining schedule is needed. -/
theorem delayTest (c : Clock) (f : S → Nat → S) (x : S) (a b : Nat)
    (diff : f x a ≠ f x b) :
    readAt c f x a b = f x a ↔ c = age := by
  cases c <;> simp [readAt, Ne.symm diff]

/-- Allow the rival to change both the clock and the entire table. -/
theorem separated {c d : Clock} {f g : S → Nat → S} {x : S} {a b : Nat}
    (diff : f x a ≠ f x b)
    (left : readAt c f x a a = readAt d g x a a)
    (right : readAt c f x b b = readAt d g x b b)
    (late : readAt c f x a b = readAt d g x a b) : c = d := by
  simp only [aligned] at left right
  cases c <;> cases d <;> simp_all [readAt]

/-- External apparatus that also knows the episode reset can duplicate
    every age response, even on delayed runs. -/
def beacon (f : S → Nat → S) (x : S) (reset tick : Nat) := f x (tick - reset)

theorem resetMimic (f : S → Nat → S) (x : S) (a t : Nat) (h : a ≤ t) :
    beacon f x (t - a) t = readAt age f x a t := by
  simp only [beacon,readAt]
  congr 1
  omega

/-- Physical origin is unidentifiable given access even to every response
    indexed by site, reset tick and elapsed age. -/
theorem noLocationDecoder (f : S → Nat → S) :
    ¬ ∃ decode : (S → Nat → Nat → S) → Bool,
      decode (fun x _ a => f x a) = true ∧
      decode (fun x r a => beacon f x r (r + a)) = false := by
  rintro ⟨decode,h1,h2⟩
  have same : (fun x r a => beacon f x r (r + a)) = (fun x _ a => f x a) := by
    funext x r a
    simp only [beacon]
    congr 1
    omega
  rw [same, h1] at h2
  contradiction

end HiddenTime

#print axioms HiddenTime.aligned
#print axioms HiddenTime.noAlignedDecoder
#print axioms HiddenTime.missingState
#print axioms HiddenTime.delayTest
#print axioms HiddenTime.separated
#print axioms HiddenTime.resetMimic
#print axioms HiddenTime.noLocationDecoder
