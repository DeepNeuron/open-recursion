import Std

/-! A vertex potential is a signed log gain. Each observed pairing
constrains a difference, with its own nonnegative integer error radius. -/
namespace Grounding

structure Network (V E : Type) where
  left : E → V
  right : E → V
  radius : E → Nat
  allowed : (E → Prop) → Prop

variable {V E : Type} (G : Network V E)

def clean (a b : E → Prop) (e : E) := ¬a e ∧ ¬b e

/-- Undirected walks of total radius at most the last argument.
The two candidate explanations may discard different edge sets. -/
inductive Path (a b : E → Prop) (u : V) : V → Nat → Prop where
  | start (n) : Path a b u u n
  | forward (e : E) {n} : clean a b e → Path a b u (G.left e) n →
      Path a b u (G.right e) (n + G.radius e)
  | backward (e : E) {n} : clean a b e → Path a b u (G.right e) n →
      Path a b u (G.left e) (n + G.radius e)

variable {G} {a b : E → Prop} {u v : V}

theorem Path.weaken {n m} (h : Path G a b u v n) (le : n ≤ m) :
    Path G a b u v m := by
  induction h generalizing m with
  | start => exact .start _
  | forward e ok _ ih =>
    have k := Path.forward e ok (ih (m := m - G.radius e) (by omega))
    rwa [Nat.sub_add_cancel (by omega)] at k
  | backward e ok _ ih =>
    have k := Path.backward e ok (ih (m := m - G.radius e) (by omega))
    rwa [Nat.sub_add_cancel (by omega)] at k

/-- A capped minimum exists even for an infinite graph with no path. -/
theorem capped (P : Nat → Prop) (n : Nat) :
    ∃ k ≤ n, (k = n ∨ P k) ∧ ∀ j, P j → k ≤ j := by
  induction n with
  | zero => exact ⟨0,by omega,.inl rfl,fun _ _ => by omega⟩
  | succ n ih =>
    obtain ⟨k,le,h,minimal⟩ := ih
    by_cases e : P k
    · exact ⟨k,by omega,.inr e,minimal⟩
    have := h.resolve_right e
    refine ⟨n+1,by omega,.inl rfl,?_⟩
    intro j hj
    have := minimal j hj
    have ne : k ≠ j := fun eq => e (eq.symm ▸ hj)
    omega

/-- Truncated shortest distances give an explicit obstruction to a
smaller ambiguity bound. A disconnected endpoint can be arbitrarily far. -/
theorem potential {k : Nat} (miss : ¬ Path G a b u v k) :
    ∃ z : V → Int, z u = 0 ∧ z v = (k : Int)+1 ∧
      ∀ e, clean a b e →
        z (G.left e) ≤ z (G.right e) + (G.radius e : Int) ∧
        z (G.right e) ≤ z (G.left e) + (G.radius e : Int) := by
  let p := fun x => capped (Path G a b u x) (k+1)
  let d := fun x => Classical.choose (p x)
  have spec : ∀ x, d x ≤ k+1 ∧ (d x = k+1 ∨ Path G a b u x (d x)) ∧
      ∀ j, Path G a b u x j → d x ≤ j := fun x => Classical.choose_spec (p x)
  refine ⟨fun x => (d x : Int),?_,?_,?_⟩ <;> dsimp only
  · have := (spec u).2.2 0 (.start 0)
    omega
  · rcases (spec v).2.1 with eq|path
    · omega
    · have := (spec v).1
      have : ¬ d v ≤ k := fun le => miss (path.weaken le)
      omega
  · intro e ok
    obtain ⟨l,hl,ml⟩ := spec (G.left e)
    obtain ⟨r,hr,mr⟩ := spec (G.right e)
    constructor
    · rcases hr with eq|path
      · omega
      · have := ml _ (.backward e ok path)
        omega
    · rcases hl with eq|path
      · omega
      · have := mr _ (.forward e ok path)
        omega

end Grounding
