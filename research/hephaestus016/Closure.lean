import Std

namespace Standing

variable {X : Type}
abbrev Rule (X : Type) := X → Bool

/-- r x y means that declining x commits a monotone judge to declining y. -/
structure OrderLaw (r : X → X → Bool) : Prop where
  refl : ∀ x, r x x = true
  trans : ∀ {x y z}, r x y = true → r y z = true → r x z = true

def Mono (r : X → X → Bool) (f : Rule X) : Prop :=
  ∀ ⦃x y⦄, r x y = true → f x = true → f y = true

def acceptsAll (xs : List X) (f : Rule X) : Prop := ∀ x ∈ xs, f x = true

def close (r : X → X → Bool) (yes : List X) (x : X) : Bool :=
  yes.any fun p => r p x

def cut (r : X → X → Bool) (t : X) (f : Rule X) (x : X) : Bool :=
  f x && !(r x t)

/-- Each occurrence contributes one unit. Repetition implements integer weights. -/
def distance (grid : List X) (f g : Rule X) :=
  grid.countP fun x => f x != g x

def bound (r : X → X → Bool) (grid yes : List X) (t : X) :=
  grid.countP fun x => close r yes x && r x t

variable {r : X → X → Bool} {f g : Rule X} {yes : List X}

theorem least (hf : Mono r f) (data : acceptsAll yes f) {x : X}
    (h : close r yes x = true) : f x = true := by
  obtain ⟨a, ha, rel⟩ := List.any_eq_true.mp h
  exact hf rel (data a ha)

theorem closure_mono (law : OrderLaw r) (xs : List X) : Mono r (close r xs) := by
  intro a b ab ha
  obtain ⟨x, hx, rel⟩ := List.any_eq_true.mp ha
  exact List.any_eq_true.mpr ⟨x, hx, law.trans rel ab⟩

theorem covers (law : OrderLaw r) (xs : List X) : acceptsAll xs (close r xs) :=
  fun x hx => List.any_eq_true.mpr ⟨x, hx, law.refl x⟩

theorem cut_mono (law : OrderLaw r) (hf : Mono r f) (t : X) : Mono r (cut r t f) := by
  intro x y xy hx
  simp only [cut, Bool.and_eq_true, Bool.not_eq_true'] at hx ⊢
  refine ⟨hf xy hx.1, ?_⟩
  cases e : r y t with
  | false => rfl
  | true => have bad := law.trans xy e; simp [hx.2] at bad

theorem forced {x t : X} (hf : Mono r f) (data : acceptsAll yes f)
    (hg : Mono r g) (take : g t = false)
    (h : (close r yes x && r x t) = true) : (f x != g x) = true := by
  obtain ⟨pos, rel⟩ := Bool.and_eq_true _ _ |>.mp h
  have fx := least hf data pos
  cases e : g x with
  | false => simp [fx]
  | true => have bad := hg rel e; simp [take] at bad

theorem lower (grid : List X) {t : X} (hf : Mono r f) (data : acceptsAll yes f)
    (hg : Mono r g) (take : g t = false) :
    bound r grid yes t ≤ distance grid f g := by
  unfold bound distance
  induction grid with
  | nil => simp
  | cons x xs ih =>
    simp only [List.countP_cons]
    by_cases h : (close r yes x && r x t) = true
    · simp [h, forced hf data hg take h, ih]
    · simp only [if_neg h]
      omega

theorem attained (law : OrderLaw r) (grid ys : List X) (t : X) :
    let past := close r ys
    let next := cut r t past
    Mono r past ∧ acceptsAll ys past ∧ Mono r next ∧ next t = false ∧
      distance grid past next = bound r grid ys t := by
  have m := closure_mono law ys
  refine ⟨m, covers law ys, cut_mono law m t, by simp [cut, law.refl], ?_⟩
  unfold distance bound
  congr 1
  funext x
  unfold cut
  cases close r ys x <;> cases r x t <;> rfl

/-- Any old negative labels respected by a completion survive taking its least closure. -/
theorem respects_no (hf : Mono r f) (data : acceptsAll yes f) {x : X}
    (hx : f x = false) : close r yes x = false := by
  cases h : close r yes x with
  | false => rfl
  | true => have bad := least hf data h; simp [hx] at bad

/-- The opposite verdict uses the reverse order with all answers complemented. -/
theorem dual (hf : Mono r f) : Mono (fun x y => r y x) (fun x => !f x) := by
  intro a b rel h
  cases hb : f b with
  | false => simp [hb]
  | true => have ha := hf rel hb; simp [ha] at h

#print axioms forced
#print axioms lower
#print axioms attained
#print axioms respects_no
#print axioms dual
end Standing
