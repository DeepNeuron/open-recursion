import Std

namespace Cave

/-- A resettable deterministic apparatus. The observer sees a reading,
which need not expose the full physical state. -/
structure Lab (S A Y : Type) where
  initial : S
  step : S → A → S
  see : S → Y

variable {S A Y : Type} (L : Lab S A Y)

def run (s : S) (word : List A) : S := word.foldl L.step s

def after (word : List A) := run L L.initial word

def visible (word : List A) := L.see (after L word)

def Reach (y : Y) := ∃ word, visible L word = y

theorem extend (w : List A) (a : A) :
    after L (w ++ [a]) = L.step (after L w) a := by
  simp [after,run]

/-- No unseen history behind a reading changes the next visible result.
This is a premise on reachable states, not inferred from sampled loops. -/
def Predictive :=
  ∀ u v, visible L u = visible L v → ∀ a,
    visible L (u ++ [a]) = visible L (v ++ [a])

/-- A table of actual histories. One representative per reading suffices
when the readings are predictive. No bound on the number of states. -/
def Closed (reps : List (List A)) :=
  ∀ w ∈ reps, ∀ a, visible L (w ++ [a]) ∈ reps.map (visible L)

theorem exact_iff (law : Predictive L) (reps : List (List A))
    (seed : [] ∈ reps) :
    Closed L reps ↔ ∀ y, Reach L y ↔ y ∈ reps.map (visible L) := by
  constructor
  · intro closed y
    constructor
    · rintro ⟨w,rfl⟩
      suffices ∀ n : Nat, ∀ u : List A, u.length ≤ n →
          visible L u ∈ reps.map (visible L) from this w.length w (by omega)
      intro n
      induction n with
      | zero =>
        intro u h
        have eq : u = [] := List.length_eq_zero_iff.mp (by omega)
        exact List.mem_map.mpr ⟨[],seed,by rw [eq]⟩
      | succ n ih =>
        intro u h
        by_cases e : u = []
        · exact List.mem_map.mpr ⟨[],seed,by rw [e]⟩
        have decomp := List.dropLast_concat_getLast e
        obtain ⟨v,hv,eq⟩ := List.mem_map.mp (ih u.dropLast (by simp; omega))
        have next := closed v hv (u.getLast e)
        rwa [law _ _ eq,decomp] at next
    · intro m
      obtain ⟨w,_,hw⟩ := List.mem_map.mp m
      exact ⟨w,hw⟩
  · intro h w _ a
    exact (h _).mp ⟨w ++ [a],rfl⟩

/-- A single conflicting continuation refutes a proposed observable
state description. All finite continuations must agree if it is valid. -/
theorem continuation (law : Predictive L) (u v : List A)
    (eq : visible L u = visible L v) (z : List A) :
    visible L (u ++ z) = visible L (v ++ z) := by
  induction z generalizing u v with
  | nil => simpa
  | cons a z ih =>
    simpa using ih (u ++ [a]) (v ++ [a]) (law u v eq a)

/-- A lower bound that does not require predictive readings. If any
two histories in a panel have a distinguishing suffix, every deterministic
implementation reproducing the observations needs that many states. -/
theorem distinct_states {I : Type} (panel : I → List A)
    (challenge : ∀ i j, i ≠ j → ∃ z,
      visible L (panel i ++ z) ≠ visible L (panel j ++ z)) :
    ∀ i j, after L (panel i) = after L (panel j) → i = j := by
  intro i j eq
  apply Classical.byContradiction
  intro ne
  obtain ⟨z,diff⟩ := challenge i j ne
  apply diff
  change run L _ _ = run L _ _ at eq
  simp only [visible,after,run,List.foldl_append]
  unfold run at eq
  rw [eq]

end Cave
#print axioms Cave.exact_iff
#print axioms Cave.distinct_states
