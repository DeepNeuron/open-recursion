import Pairing

namespace Afterlife
variable {T S L : Type}

/-- The future profile of each observation is a function of a later task.
    A summary supports every task exactly iff its collisions are harmless. -/
theorem sufficient (profile : T → L → Bool) (save : T → S) :
    (∃ decode : S → L → Bool, ∀ t l, decode (save t) l = profile t l) ↔
    ∀ x y, save x = save y → profile x = profile y := by
  classical
  constructor
  · rintro ⟨decode,h⟩ x y eq
    funext l
    rw [← h,← h y,eq]
  · intro h
    refine ⟨fun s => if e : ∃ t, save t = s then profile e.choose else fun _ => false, ?_⟩
    intro t l
    have ex : ∃ u, save u = save t := ⟨t,rfl⟩
    simp only [dif_pos ex]
    exact congrFun (h _ _ ex.choose_spec) l

/-- Distinct unordered pairs have distinct future profiles. Orient the
    first pair so its missing endpoint is x. -/
theorem separates {X : Type} [DecidableEq X] (p : Bool) (x y i j : X)
    (xy : x ≠ y) (xi : x ≠ i) (xj : x ≠ j) :
    answer p x y ≠ answer p i j := by
  intro eq
  have bad := congrFun eq (fun z => decide (z = x))
  cases p <;> simp [answer,compareBits,Ne.symm xy,Ne.symm xi,Ne.symm xj] at bad

/-- Two alternative carriers for the very same answer. The first field
    is a committed request and the second a retained private record. -/
def queued (f : T → L → Bool) (request _record : T) := f request
def delayed (f : T → L → Bool) (_request record : T) := f record

theorem natural (f : T → L → Bool) (t : T) : queued f t t = delayed f t t := rfl

theorem cross (f : T → L → Bool) (t replacement : T) :
    (∃ l, queued f t replacement l ≠ delayed f t replacement l) ↔
    f t ≠ f replacement := by
  constructor
  · rintro ⟨l,h⟩ e
    exact h (congrFun e l)
  · intro ne
    apply Classical.byContradiction
    intro no
    apply ne
    funext l
    exact Classical.byContradiction (fun bad => no ⟨l,bad⟩)

/-- Even the complete natural response surface can fail to determine
    whether overwriting the record ever changes the response. -/
theorem no_locator (f : T → L → Bool) (x y : T) (diff : f x ≠ f y) :
    ¬ ∃ judge : (T → L → Bool) → Prop, ∀ system : T → T → L → Bool,
        judge (fun t => system t t) ↔ system x x ≠ system x y := by
  rintro ⟨judge,h⟩
  have yes := (h (delayed f)).mpr diff
  exact (h (queued f)).mp yes rfl

/-- Even perfect retention of measurements cannot replace a variable
    lesson. A fixed answer succeeds on exactly one polarity. -/
theorem before_lesson (a b guess : Bool) :
    (guess == compareBits false a b).toNat + (guess == compareBits true a b).toNat = 1 := by
  cases a <;> cases b <;> cases guess <;> decide

/-- Within a closed carrier, the old observation must have changed the
    saved state whenever a later task can distinguish the observations.
    The task is identical across the two evaluations. -/
theorem changed {X : Type} [DecidableEq X] (p : Bool) (x y i j : X)
    (xy : x ≠ y) (xi : x ≠ i) (xj : x ≠ j)
    (read : S → World X → Bool) (s t : S)
    (hs : ∀ w, read s w = answer p x y w)
    (ht : ∀ w, read t w = answer p i j w) : s ≠ t := by
  intro eq
  apply separates p x y i j xy xi xj
  funext w
  rw [← hs,← ht,eq]

end Afterlife
