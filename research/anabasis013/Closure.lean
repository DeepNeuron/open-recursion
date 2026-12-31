import History
namespace Revision

variable {V : Type} {j : Bool} {f : (V → Bool) → Bool}

theorem exchange (a b c d : Bool) :
    apply (found j) (apply (found j) a b) (apply (found j) c d) =
    apply (found j) (apply (found j) a c) (apply (found j) b d) := by
  cases j <;> cases a <;> cases b <;> cases c <;> cases d <;> rfl

theorem quiet (h : Generated j f) : f (fun _ => false) = false := by
  induction h with
  | zero => rfl
  | slot _ => rfl
  | join _ _ a b => simp only [a,b]; rfl

theorem preserve (h : Generated j f) (x y : V → Bool) :
    f (fun i => apply (found j) (x i) (y i)) =
      apply (found j) (f x) (f y) := by
  induction h with
  | zero => rfl
  | slot _ => rfl
  | join _ _ a b => simp only [a,b]; exact exchange _ _ _ _

variable [DecidableEq V]

-- Build any clamp as a combination of singleton clamps. For parity use
-- distinct slots, so an active bit is never counted twice.
theorem decomposes (h : Generated j f) (xs : List V) :
    f (fun i => fold j xs (single i)) = fold j xs (fun i => f (single i)) := by
  induction xs with
  | nil => exact quiet h
  | cons a xs ih =>
    have eq : (fun i => single i a) = single a := by
      funext i
      simp [single, eq_comm]
    have step := preserve h (fun i => single i a) (fun i => fold j xs (single i))
    rw [ih, eq] at step
    simp only [fold]
    exact step

-- Thus even arbitrary nested terms with repeated slots cannot introduce
-- a new observational distinction beyond their singleton responses.
theorem determined {g : (V → Bool) → Bool} (hf : Generated j f) (hg : Generated j g)
    (same : ∀ i, f (single i) = g (single i)) (x : V → Bool)
    (finite : ∃ xs : List V, xs.Nodup ∧ ∀ i, x i = true ↔ i ∈ xs) :
    f x = g x := by
  obtain ⟨xs,nd,hx⟩ := finite
  have eq : x = (fun i => fold j xs (single i)) := by
    funext i
    exact Bool.eq_iff_iff.mpr ((hx i).trans (isolated j i xs nd).symm)
  rw [eq, decomposes hf, decomposes hg, funext same]

end Revision
