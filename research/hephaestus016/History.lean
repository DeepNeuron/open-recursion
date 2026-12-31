import Closure

namespace Standing

variable {X : Type}

/-- Enumerate positive observations retained after deleting at most n rows. -/
def retained : List X → Nat → List (List X)
  | [], _ => [[]]
  | x :: xs, 0 => [x :: xs]
  | x :: xs, n+1 =>
    (retained xs (n+1)).map (x :: ·) ++ retained xs n

def misses (xs : List X) (f : Rule X) := xs.countP fun x => !f x

theorem retain_fit (xs : List X) (f : Rule X) (n : Nat) (ok : misses xs f ≤ n) :
    ∃ ys ∈ retained xs n, acceptsAll ys f := by
  induction xs generalizing n with
  | nil => exact ⟨[], by simp [retained], by simp [acceptsAll]⟩
  | cons x xs ih =>
    cases hx : f x with
    | true =>
      have tail : misses xs f ≤ n := by simpa [misses, List.countP_cons, hx] using ok
      obtain ⟨ys, hy, fits⟩ := ih n tail
      refine ⟨x :: ys, ?_, ?_⟩
      · cases n with
        | succ k => exact List.mem_append_left _ (List.mem_map_of_mem hy)
        | zero =>
          have singleton : retained xs 0 = [xs] := by cases xs <;> rfl
          simp [singleton] at hy
          simp [retained, hy]
      · intro a ha
        rcases List.mem_cons.mp ha with rfl | h
        · exact hx
        · exact fits a h
    | false =>
      have plus : misses xs f + 1 ≤ n := by simpa [misses, List.countP_cons, hx] using ok
      cases n with
      | zero => omega
      | succ k =>
        obtain ⟨ys, hy, fits⟩ := ih k (by omega)
        exact ⟨ys, List.mem_append_right _ hy, fits⟩

def mistakes (yes no : List X) (f : Rule X) :=
  misses yes f + no.countP f

def Possible (r : X → X → Bool) (grid yes no : List X)
    (t : X) (errors budget : Nat) (answer : Bool) : Prop :=
  ∃ f g : Rule X, Mono r f ∧ Mono r g ∧ mistakes yes no f ≤ errors ∧
    distance grid f g ≤ budget ∧ g t = answer

/-- No negative answers are needed for this lower bound. The witness
for sharpness must still fit both positive and negative observations. -/
theorem obstruction {r : X → X → Bool} {grid yes no : List X} {t : X}
    {errors budget minimum : Nat}
    (cert : ∀ ys ∈ retained yes errors, minimum ≤ bound r grid ys t)
    (p : Possible r grid yes no t errors budget false) : minimum ≤ budget := by
  obtain ⟨f, g, hf, hg, ok, dist, take⟩ := p
  have h : misses yes f ≤ errors := Nat.le_trans (Nat.le_add_right _ _) ok
  obtain ⟨ys, hy, fits⟩ := retain_fit yes f errors h
  exact Nat.le_trans (cert ys hy) (Nat.le_trans (lower grid hf fits hg take) dist)

theorem witness {r : X → X → Bool} (law : OrderLaw r) {grid yes no : List X} {t : X}
    {errors budget : Nat} (ys : List X)
    (ok : mistakes yes no (close r ys) ≤ errors)
    (cheap : bound r grid ys t ≤ budget) :
    Possible r grid yes no t errors budget false := by
  obtain ⟨hf, _, hg, take, exactCost⟩ := attained law grid ys t
  exact ⟨_, _, hf, hg, ok, by rw [exactCost]; exact cheap, take⟩

/-- With no effective limit on transfer, either constant prospective rule works. -/
theorem unrestricted {r : X → X → Bool} {grid yes no : List X} {t : X}
    {errors : Nat} {f : Rule X} (hf : Mono r f)
    (ok : mistakes yes no f ≤ errors) (a : Bool) :
    Possible r grid yes no t errors grid.length a :=
  ⟨f, fun _ => a, hf, fun _ _ _ h => h, ok, List.countP_le_length, rfl⟩

#print axioms retain_fit
#print axioms obstruction
#print axioms witness
#print axioms unrestricted
end Standing
