import Std
namespace Reference

/-- A target is determined by a view if every observational class is
homogeneous for the target. No size or computational bound is assumed. -/
def Determines {X V T : Type} (view : X → V) (target : X → T) : Prop :=
  ∀ x y, view x = view y → target x = target y

theorem decoder {X V T : Type} [Nonempty T] (view : X → V) (target : X → T) :
    Determines view target ↔ ∃ read : V → T, ∀ x, read (view x) = target x := by
  classical
  constructor
  · intro h
    let read (v : V) : T :=
      if p : ∃ x, view x = v then target (Classical.choose p) else Classical.choice (inferInstance : Nonempty T)
    refine ⟨read, fun x => ?_⟩
    have p : ∃ y, view y = view x := ⟨x, rfl⟩
    unfold read
    rw [dif_pos p]
    exact h _ _ (Classical.choose_spec p)
  · rintro ⟨read, h⟩ x y e
    rw [← h x, ← h y, e]

/-- Every representation that answers the world questions exactly must
also settle self-support iff the world answers already separate support. -/
theorem boundary {X W S : Type} (world : X → W) (support : X → S) :
    (∀ (V : Type) (view : X → V), Determines view world → Determines view support) ↔
    Determines world support := by
  constructor
  · intro h
    exact h W world (fun _ _ e => e)
  · intro h _ view hv x y e
    exact h x y (hv x y e)

/-- The same criterion when each world has an arbitrary set of possible
observer locations. Exact naming is stronger than necessary. -/
theorem unlocated {W I S : Type} (need : W → I → S) :
    Determines (fun p : W × I => p.1) (fun p => need p.1 p.2) ↔
    ∀ w i j, need w i = need w j := by
  constructor
  · intro h w i j
    exact h (w, i) (w, j) rfl
  · rintro h ⟨w,i⟩ ⟨u,j⟩ e
    change w = u at e
    subst u
    exact h w i j

theorem located {W I S V : Type} (need : W → I → S) (v : W × I → V)
    (glob : Determines v Prod.fst) (here : Determines v Prod.snd) :
    Determines v (fun p => need p.1 p.2) := by
  intro x y h
  change need x.1 x.2 = need y.1 y.2
  rw [glob x y h, here x y h]

-- Arbitrarily many rounds, adaptive questions and arbitrary internal state.
def evolve {W Q A M : Type} (answer : W → Q → A)
    (ask : M → Q) (update : M → A → M) (w : W) (start : M) : Nat → M
  | 0 => start
  | n+1 =>
    let m := evolve answer ask update w start n
    update m (answer w (ask m))

theorem sameTranscript {W Q A M : Type} (answer : W → Q → A)
    (ask : M → Q) (update : M → A → M) (x y : W) (start : M)
    (equal : ∀ q, answer x q = answer y q) (n : Nat) :
    evolve answer ask update x start n = evolve answer ask update y start n := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [evolve, ih, equal]

-- A complete third-person predictor can still be wrong on the local row.
theorem cannotGuess {S : Type} (a b : S) (diff : a ≠ b) (guess : S) :
    ¬ (guess = a ∧ guess = b) := by
  rintro ⟨ha,hb⟩
  exact diff (ha.symm.trans hb)

/-- A singleton-valued causal marker is sufficient only if the observer
can relate the marker to this particular occurrence of the query. -/
theorem sharedMarker {W I S M : Type} (need : W → I → S) (mark : W → M)
    (w : W) (i j : I) (diff : need w i ≠ need w j) :
    ¬ Determines (fun p : W × I => (p.1, mark p.1)) (fun p => need p.1 p.2) := by
  intro h
  exact diff (h (w,i) (w,j) rfl)

-- One missed vital prediction passes any accuracy requirement 1 - 1/(k+1)
-- when enough irrelevant, correct outputs are attached. Cross-multiplied.
theorem dilution (k : Nat) :
    k*(16+k) < (k+1)*(15+k) := by
  simp only [Nat.add_mul, Nat.mul_add, Nat.one_mul]
  omega

#print axioms decoder
#print axioms boundary
#print axioms unlocated
#print axioms located
#print axioms sameTranscript
#print axioms cannotGuess
#print axioms sharedMarker
#print axioms dilution
end Reference
