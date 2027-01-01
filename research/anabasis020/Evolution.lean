import Std

namespace Unobserved

variable {S : Type}

abbrev Record (S : Type) := S → S → Prop

def combine (r s : Record S) : Record S := fun x y => r x y ∨ s x y

def consistent (r : Record S) : Prop :=
  ∀ x y z, r x y → r x z → y = z

def fits (f : S → S) (r : Record S) : Prop :=
  ∀ x y, r x y → f x = y

/-- Unknown successors can be filled in, for example with self loops. -/
theorem canExtend (r : Record S) : (∃ f, fits f r) ↔ consistent r := by
  classical
  constructor
  · rintro ⟨f,h⟩ x y z hy hz
    exact (h x y hy).symm.trans (h x z hz)
  · intro h
    refine ⟨fun x => if e : ∃ y, r x y then Classical.choose e else x, ?_⟩
    intro x y edge
    have e : ∃ z, r x z := ⟨y, edge⟩
    simp only [dif_pos e]
    exact h x _ y (Classical.choose_spec e) edge

def edges : S → List S → Record S
  | _, [] => fun _ _ => False
  | x, y :: tail => fun u v => (u = x ∧ v = y) ∨ edges y tail u v

def orbit (f : S → S) (x : S) : Nat → List S
  | 0 => []
  | n + 1 => f x :: orbit f (f x) n

theorem fitsUnion (f : S → S) (r s : Record S) :
    fits f (combine r s) ↔ fits f r ∧ fits f s := by
  constructor
  · exact fun h => ⟨fun x y e => h x y (.inl e), fun x y e => h x y (.inr e)⟩
  · rintro ⟨hr,hs⟩ x y (e|e)
    · exact hr x y e
    · exact hs x y e

theorem fitsEdges (f : S → S) (x : S) (ys : List S) :
    fits f (edges x ys) ↔ orbit f x ys.length = ys := by
  induction ys generalizing x with
  | nil => simp [fits,edges,orbit]
  | cons y tail ih =>
    simp only [List.length_cons, orbit, List.cons.injEq]
    constructor
    · intro h
      have hx := h x y (.inl ⟨rfl,rfl⟩)
      exact ⟨hx, hx.symm ▸ (ih y).mp (fun u v e => h u v (.inr e))⟩
    · rintro ⟨hx,he⟩ u v h
      rw [hx] at he
      rcases h with ⟨rfl,rfl⟩ | e
      · exact hx
      · exact (ih y).mpr he u v e

/-- Exact test for any candidate natural path, including the observed word.
    Failure for the observed word rules out zero effect. -/
theorem pathIff (r : Record S) (x : S) (ys : List S) :
    (∃ f, fits f r ∧ orbit f x ys.length = ys) ↔ consistent (combine r (edges x ys)) := by
  simp only [← canExtend, fitsUnion, fitsEdges]

/-- Only the tail of the monitored execution is transported under a pulse.
    An empty candidate set rejects this model. -/
theorem pulseIff (r : Record S) (x first : S) (tail natural : List S)
    (len : natural.length = tail.length + 1) :
    (∃ f, fits f r ∧ orbit f first tail.length = tail ∧
      orbit f x (tail.length + 1) = natural) ↔
    consistent (combine (combine r (edges first tail)) (edges x natural)) := by
  rw [← pathIff, len]
  simp only [fitsUnion, fitsEdges, and_assoc]

/-- If the monitored tail really follows the same law, an effect anywhere
    is equivalent to a difference at the first step. -/
theorem pulseEffect (f : S → S) (x first : S) (n : Nat) :
    orbit f x (n+1) ≠ first :: orbit f first n ↔ f x ≠ first := by
  rw [orbit]
  constructor
  · intro h e
    exact h (by rw [e])
  · intro h e
    exact h (List.cons.inj e).1

/-- Even if transport is false, a truly unchanged trajectory would pass
    the pulse test. Thus a false definite verdict can only miss an effect. -/
theorem unchangedAdmitsPulse (f : S → S) (r : Record S) (hr : fits f r)
    (x first : S) (tail : List S) (same : orbit f x (tail.length+1) = first :: tail) :
    ∃ g, fits g r ∧ orbit g first tail.length = tail ∧
      orbit g x (tail.length+1) = first :: tail := by
  refine ⟨f,hr,?_,same⟩
  rw [orbit, List.cons.injEq] at same
  rw [← same.1]
  exact same.2

/-- Transport cannot turn a possible unchanged trajectory into an impossible
    one. For a verdict, additionally require that the pulse model is feasible. -/
theorem sameEffectTest (r : Record S) (x first : S) (tail : List S) :
    (∀ f, fits f r → orbit f x (tail.length+1) ≠ first :: tail) ↔
    (∀ f, fits f r → orbit f first tail.length = tail →
      orbit f x (tail.length+1) ≠ first :: tail) := by
  constructor
  · exact fun h f hr _ => h f hr
  · intro h f hr same
    obtain ⟨g,hg,ht,hs⟩ := unchangedAdmitsPulse f r hr x first tail same
    exact h g hg ht hs

/-- Exact identification of a realized natural word needs the outgoing
    edges along that word, and no others. Missing even one permits an
    alternative law when the state space has at least two elements. -/
theorem exactIffCovered (r : Record S) (x : S) (ys : List S) (f : S → S)
    (hr : fits f r) (realized : orbit f x ys.length = ys)
    (other : ∀ y : S, ∃ z, z ≠ y) :
    (∀ g, fits g r → orbit g x ys.length = ys) ↔
    (∀ a b, edges x ys a b → r a b) := by
  classical
  constructor
  · intro unique a b edge
    apply Classical.byContradiction
    intro missing
    have fab := (fitsEdges f x ys).mpr realized a b edge
    obtain ⟨z,ne⟩ := other b
    let g : S → S := fun u => if u = a then z else f u
    have hg : fits g r := by
      intro u v e
      by_cases eq : u = a
      · subst u
        have vb := (hr a v e).symm.trans fab
        exact False.elim (missing (vb ▸ e))
      · simpa only [g, if_neg eq] using hr u v e
    have gab := (fitsEdges g x ys).mpr (unique g hg) a b edge
    exact ne (by simpa [g] using gab)
  · intro covered g hg
    exact (fitsEdges g x ys).mp (fun a b e => hg a b (covered a b e))

end Unobserved

#print axioms Unobserved.canExtend
#print axioms Unobserved.fitsEdges
#print axioms Unobserved.pathIff
#print axioms Unobserved.pulseIff
#print axioms Unobserved.pulseEffect
#print axioms Unobserved.unchangedAdmitsPulse
#print axioms Unobserved.sameEffectTest
#print axioms Unobserved.exactIffCovered
