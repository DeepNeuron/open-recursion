import Std

/- A site is an aligned use or an aligned anchor. The producer types below
   contain precisely the identities observed on those sites. -/
namespace OrbitSharing

variable {I P Q : Type}

def Same (p : I → P) (q : I → Q) : Prop :=
  ∀ i j, p i = p j ↔ q i = q j

def Covers (p : I → P) : Prop := ∀ x, ∃ i, p i = x

def Rename (p : I → P) (q : I → Q) : Prop :=
  ∃ (f : P → Q) (g : Q → P),
    (∀ x, g (f x) = x) ∧ (∀ y, f (g y) = y) ∧ ∀ i, f (p i) = q i

private theorem liftMap {p : I → P} {q : I → Q}
    (hp : Covers p) (h : Same p q) : ∃ f : P → Q, ∀ i, f (p i) = q i := by
  refine ⟨fun x => q (Classical.choose (hp x)), fun i => ?_⟩
  exact (h _ i).mp (Classical.choose_spec (hp (p i)))

theorem complete {p : I → P} {q : I → Q} (hp : Covers p) (hq : Covers q) :
    Same p q ↔ Rename p q := by
  constructor
  · intro h
    obtain ⟨f, hf⟩ := liftMap hp h
    obtain ⟨g, hg⟩ := liftMap hq (p := q) (q := p) (fun i j => (h i j).symm)
    refine ⟨f, g, ?_, ?_, hf⟩
    · intro x
      obtain ⟨i, rfl⟩ := hp x
      rw [hf, hg]
    · intro y
      obtain ⟨i, rfl⟩ := hq y
      rw [hg, hf]
  · rintro ⟨f, g, left, _, matchAt⟩ i j
    rw [← matchAt i, ← matchAt j]
    exact ⟨congrArg f, fun e => (left _).symm.trans ((congrArg g e).trans (left _))⟩

theorem uniqueMap {p : I → P} {q : I → Q} (hp : Covers p)
    (f g : P → Q) (hf : ∀ i, f (p i) = q i) (hg : ∀ i, g (p i) = q i) :
    f = g := by
  funext x
  obtain ⟨i, rfl⟩ := hp x
  rw [hf, hg]

/-- The only extra comparisons between two already recorded partitions
    are cross equalities. Either side can instead be a family of anchors. -/
theorem glue {J : Type} {p : I → P} {q : I → Q} {a : J → P} {b : J → Q}
    (uses : Same p q) (anchors : Same a b) :
    Same (Sum.elim p a) (Sum.elim q b) ↔ (∀ i j, p i = a j ↔ q i = b j) := by
  constructor
  · exact fun h i j => h (.inl i) (.inr j)
  · intro h i j
    cases i <;> cases j
    · exact uses _ _
    · exact h _ _
    · exact eq_comm.trans ((h _ _).trans eq_comm)
    · exact anchors _ _

/-- Once both local partitions agree, compare only representatives of
    the two sets of blocks. Reuse the same sites on the opposite side. -/
theorem representatives {J K L : Type}
    {p : I → P} {q : I → Q} {a : J → P} {b : J → Q}
    (uses : Same p q) (anchors : Same a b) (u : K → I) (v : L → J)
    (hu : ∀ i, ∃ k, p i = p (u k)) (hv : ∀ j, ∃ l, a j = a (v l)) :
    Same (Sum.elim p a) (Sum.elim q b) ↔
      (∀ k l, p (u k) = a (v l) ↔ q (u k) = b (v l)) := by
  rw [glue uses anchors]
  constructor
  · exact fun h k l => h (u k) (v l)
  · intro cross i j
    obtain ⟨k, hi⟩ := hu i
    obtain ⟨l, hj⟩ := hv j
    rw [hi, hj, (uses _ _).mp hi, (anchors _ _).mp hj]
    exact cross k l

/-- A summary together with the background must determine the partition,
    and any such summary suffices. The decoder is only constrained on
    realized inputs. This is a comparison of information, not code length. -/
theorem minimum {W B S : Type} {Used : W → Type}
    (src : (w : W) → I → Used w) (seen : W → B) (extra : W → S)
    (cover : ∀ w, Covers (src w)) :
    (∀ u v, seen u = seen v → extra u = extra v → Rename (src u) (src v)) ↔
    ∃ read : B → S → I → I → Prop,
      ∀ w i j, read (seen w) (extra w) i j ↔ src w i = src w j := by
  constructor
  · intro ok
    refine ⟨fun b s i j => ∃ w, seen w = b ∧ extra w = s ∧ src w i = src w j, ?_⟩
    intro w i j
    constructor
    · rintro ⟨v, hb, hs, e⟩
      exact ((complete (cover v) (cover w) |>.mpr (ok v w hb hs)) i j).mp e
    · exact fun e => ⟨w, rfl, rfl, e⟩
  · rintro ⟨read, spec⟩ u v hb hs
    apply (complete (cover u) (cover v)).mp
    intro i j
    rw [← spec u, ← spec v, hb, hs]

/-- Each half has two distinct producers. The left half forces the
    identity and the right half forces a swap. -/
theorem splitFails :
    Same (fun b : Bool => b) (fun b => b) ∧
    Same (fun b : Bool => b) Bool.not ∧
    ¬ Same (Sum.elim (fun b : Bool => b) (fun b => b))
           (Sum.elim (fun b : Bool => b) Bool.not) := by
  refine ⟨fun _ _ => Iff.rfl, ?_, ?_⟩
  · intro i j
    cases i <;> cases j <;> decide
  · intro full
    have bad : false = true := (full (.inl false) (.inr false)).mp rfl
    contradiction

end OrbitSharing
