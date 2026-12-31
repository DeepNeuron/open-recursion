import Std
namespace Foresight

-- Each derivation combines retained input masks and response bits
-- using the same operation. A repeated row cancels itself.
inductive Consequence {X : Type} (combine : X → X → X) (zero : X)
    (K : X → Bool → Prop) : X → Bool → Prop
  | silent : Consequence combine zero K zero false
  | observed {x b} : K x b → Consequence combine zero K x b
  | add {x y a b} : Consequence combine zero K x a → Consequence combine zero K y b →
      Consequence combine zero K (combine x y) (a != b)

theorem spanSound {X : Type} (combine : X → X → X) (zero : X) (K : X → Bool → Prop)
    (f : X → Bool) (idle : f zero = false)
    (linear : ∀ a b, f (combine a b) = (f a != f b))
    (fits : ∀ x b, K x b → f x = b) {x : X} {b : Bool}
    (proof : Consequence combine zero K x b) : f x = b := by
  induction proof with
  | silent => exact idle
  | observed row => exact fits _ _ row
  | add _ _ ih jh => rw [linear, ih, jh]

-- Every ordinary archive from 012 has one pulse per slot. Each pulse
-- activates its source plus some later slots. With parity, ANY vector
-- of sink answers can occur. Solve for contributors in reverse order.
variable {V : Type}
def total (bits : V → Bool) : List V → Bool
  | [] => false
  | a :: as => bits a != total bits as

def propagate (later : V → List V) (bits : V → Bool) (x : V) :=
  bits x != total bits (later x)

noncomputable def back (later : V → List V) (wf : WellFounded (fun y x => y ∈ later x))
    (reply : V → Bool) : V → Bool :=
  wf.fix (C := fun _ => Bool) (fun x prior =>
    reply x != (later x).attach.foldr (fun y acc => prior y.val y.property != acc) false)

theorem foldAttach (bits : V → Bool) (xs : List V) :
    xs.attach.foldr (fun a acc => bits a.val != acc) false = total bits xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [List.attach_cons, total, List.foldr_map] at *; exact ih

theorem realize (later : V → List V) (wf : WellFounded (fun y x => y ∈ later x))
    (reply : V → Bool) (i : V) :
    propagate later (back later wf reply) i = reply i := by
  have eq : back later wf reply i =
      (reply i != total (back later wf reply) (later i)) := by
    rw [← foldAttach]
    unfold back
    rw [WellFounded.fix_eq]
  unfold propagate
  rw [eq]
  cases reply i <;> cases total (back later wf reply) (later i) <;> rfl

theorem noPulseDeletion (later : V → List V) (wf : WellFounded (fun y x => y ∈ later x))
    (reply : V → Bool) (lost : V) :
    ∃ rival, (∀ i, i ≠ lost → propagate later rival i = reply i) ∧
      propagate later rival lost ≠ reply lost := by
  classical
  let changed := fun i => if i = lost then !(reply i) else reply i
  refine ⟨back later wf changed, ?_, ?_⟩
  · intro i ne
    simp [realize, changed, ne]
  · simp [realize, changed]

end Foresight
