import Std
namespace Forgetting

-- Finite archives, arbitrarily many possible input channels.
abbrev Signal (I : Type) := I → Bool
abbrev Word (I : Type) := Signal I → Bool
variable {I : Type}

inductive Generated : Word I → Prop
  | silent : Generated (fun _ => false)
  | slot (i : I) : Generated (fun x => x i)
  | union {a b} : Generated a → Generated b → Generated (fun x => a x || b x)
  | parity {a b} : Generated a → Generated b → Generated (fun x => a x != b x)

theorem conjunction {a b : Word I} (ha : Generated a) (hb : Generated b) :
    Generated (fun x => a x && b x) := by
  have eq : (fun x => a x && b x) =
      (fun x => (a x || b x) != (a x != b x)) := by
    funext x
    cases a x <;> cases b x <;> rfl
  rw [eq]
  exact .parity (.union ha hb) (.parity ha hb)

theorem exclude {a b : Word I} (ha : Generated a) (hb : Generated b) :
    Generated (fun x => a x && !(b x)) := by
  have eq : (fun x => a x && !(b x)) =
      (fun x => (a x || b x) != b x) := by
    funext x
    cases a x <;> cases b x <;> rfl
  rw [eq]
  exact .parity (.union ha hb) hb

-- A high coordinate seeds a response at x. For each distinct other
-- pattern, a differing coordinate can then switch it off.
theorem spike (x : Signal I) (live : ∃ i, x i = true) (xs : List (Signal I)) :
    ∃ f : Word I, Generated f ∧ f x = true ∧
      ∀ z ∈ xs, z ≠ x → f z = false := by
  classical
  induction xs with
  | nil =>
    obtain ⟨i,h⟩ := live
    exact ⟨_, .slot i, h, by simp⟩
  | cons z zs ih =>
    obtain ⟨f,g,on,off⟩ := ih
    by_cases e : z = x
    · subst z
      exact ⟨f,g,on,by simpa using off⟩
    have sep : ∃ i, z i ≠ x i := by
      apply Classical.byContradiction
      intro bad
      exact e (funext fun i => Classical.byContradiction fun ne => bad ⟨i, ne⟩)
    obtain ⟨i,d⟩ := sep
    cases h : x i with
    | false =>
      have hi : z i = true := by cases k : z i <;> simp_all
      refine ⟨_, exclude g (.slot i), by simp [on,h], ?_⟩
      intro y mem ne
      rcases List.mem_cons.mp mem with rfl | rest
      · simp [hi]
      · simp [off y rest ne]
    | true =>
      have hi : z i = false := by cases k : z i <;> simp_all
      refine ⟨_, conjunction g (.slot i), by simp [on,h], ?_⟩
      intro y mem ne
      rcases List.mem_cons.mp mem with rfl | rest
      · simp [hi]
      · simp [off y rest ne]

theorem interpolate (xs : List (Signal I)) (live : ∀ x ∈ xs, ∃ i, x i = true)
    (target : Word I) : ∃ f, Generated f ∧ ∀ x ∈ xs, f x = target x := by
  induction xs with
  | nil => exact ⟨_, .silent, by simp⟩
  | cons x xs ih =>
    obtain ⟨f,g,fit⟩ := ih (fun y hy => live y (by simp [hy]))
    by_cases ok : f x = target x
    · exact ⟨f,g,by simpa [ok] using fit⟩
    obtain ⟨s,gen,on,off⟩ := spike x (live x (by simp)) xs
    refine ⟨_, .parity g gen, ?_⟩
    intro y hy
    by_cases e : y = x
    · subst y
      cases a : f x <;> cases b : target x <;> simp [a,b,on] at *
    · have mem := (List.mem_cons.mp hy).resolve_left e
      simp [fit y mem,off y mem e]

def fits (xs : List (Signal I)) (target f : Word I) := ∀ x ∈ xs, f x = target x

theorem expansionBreaks (full kept : List (Signal I)) (target : Word I)
    (live : ∀ x ∈ full, ∃ i, x i = true) (sub : ∀ x ∈ kept, x ∈ full)
    (missing : ∃ x ∈ full, x ∉ kept) :
    ∃ f, Generated f ∧ fits kept target f ∧ ¬ fits full target f := by
  classical
  obtain ⟨x,member,lost⟩ := missing
  obtain ⟨f,gen,all⟩ := interpolate full live
    (fun z => if z = x then !(target z) else target z)
  refine ⟨f,gen,?_,?_⟩
  · intro z present
    have ne : z ≠ x := fun e => lost (e ▸ present)
    simpa [ne] using all z (sub z present)
  · intro good
    have h := all x member
    simp [good x member] at h

end Forgetting
