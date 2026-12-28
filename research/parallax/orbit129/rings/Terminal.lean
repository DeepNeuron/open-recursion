import Std

namespace AtomicFamily

variable {V : Type} (E B : V → V → Prop) (R : V → Prop)

-- B relates events already grouped into the same chosen block.
def Timed (t : V → Nat) :=
  (∀ x y, B x y → t x = t y) ∧
  (∀ x y, E x y → ¬ B x y → t x < t y)

def AddBlock (x y : V) := B x y ∨ (R x ∧ R y)

inductive Inside : V → V → Prop where
  | here {x} : R x → Inside x x
  | step {x y z} : R x → E x y → Inside y z → Inside x z

def Terminal (out : V) :=
  R out ∧ (∀ x, R x → Inside E R x out) ∧
  ∀ x y, R x → E x y → ¬ R y → x = out

/-- Delay every event of R to the time of its sole exit producer.
    Existing disjoint contractions and all their times stay fixed. -/
theorem postpone (out : V) (one : Terminal E R out)
    (apart : ∀ x y, B x y → ¬ R x ∧ ¬ R y)
    (t : V → Nat) (ok : Timed E B t) :
    ∃ s, Timed E (AddBlock B R) s ∧ ∀ x, ¬ R x → s x = t x := by
  classical
  have path_le : ∀ x y, Inside E R x y → t x ≤ t y := by
    intro x y path
    induction path with
    | here => exact Nat.le_refl _
    | step hx e _ ih =>
      have before := ok.2 _ _ e (fun b => (apart _ _ b).1 hx)
      exact Nat.le_trans (Nat.le_of_lt before) ih
  let s := fun x => if R x then t out else t x
  refine ⟨s, ⟨?_, ?_⟩, fun x hx => by simp [s, hx]⟩
  · rintro x y (old | ⟨hx, hy⟩)
    · obtain ⟨hx, hy⟩ := apart _ _ old
      simp [s, hx, hy, ok.1 _ _ old]
    · simp [s, hx, hy]
  · intro x y edge outside
    have lt := ok.2 _ _ edge (fun b => outside (Or.inl b))
    by_cases hx : R x
    · have hy : ¬ R y := fun h => outside (Or.inr ⟨hx, h⟩)
      have e := one.2.2 _ _ hx edge hy
      simp only [s, if_pos hx, if_neg hy]
      exact e ▸ lt
    · by_cases hy : R y
      · simp only [s, if_neg hx, if_pos hy]
        exact Nat.lt_of_lt_of_le lt (path_le _ _ (one.2.1 y hy))
      · simpa [s, hx, hy] using lt

theorem essential_has_no_terminal
    (apart : ∀ x y, B x y → ¬ R x ∧ ¬ R y)
    (before : ∃ t, Timed E B t)
    (after : ¬ ∃ s, Timed E (AddBlock B R) s) :
    ¬ ∃ out, Terminal E R out := by
  rintro ⟨out, one⟩
  obtain ⟨t, ok⟩ := before
  obtain ⟨s, valid, _⟩ := postpone E B R out one apart t ok
  exact after ⟨s, valid⟩

end AtomicFamily
