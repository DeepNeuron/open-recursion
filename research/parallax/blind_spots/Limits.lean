import BlindSpot

namespace BlindSpot
variable {C O A Q R : Type}

/-- Every conflict has a witness no longer than the action list.
    For each action retain one case excluding that action. -/
theorem small_witness (ok : C → A → Prop) (s : C → Prop)
    (acts : List A) (all : ∀ a, a ∈ acts) (bad : Conflict ok s) :
    ∃ xs : List C, xs.length ≤ acts.length ∧ (∀ c ∈ xs, s c) ∧
      Conflict ok (fun c => c ∈ xs) := by
  classical
  have excluded (a : A) : ∃ c, s c ∧ ¬ ok c a := by
    apply Classical.byContradiction
    intro h
    exact bad ⟨a, fun c hc => Classical.byContradiction fun n => h ⟨c,hc,n⟩⟩
  let pick := fun a => Classical.choose (excluded a)
  refine ⟨acts.map pick, by simp,?_,?_⟩
  · intro c hc
    obtain ⟨a,_,rfl⟩ := List.mem_map.mp hc
    exact (Classical.choose_spec (excluded a)).1
  · rintro ⟨a,h⟩
    exact (Classical.choose_spec (excluded a)).2
      (h (pick a) (List.mem_map.mpr ⟨a,all a,rfl⟩))

/-- The audit only needs conflicts up to the action bound. -/
theorem bounded_library_iff [Nonempty A] (v : C → O) (ok : C → A → Prop)
    (read : Q → C → R) (acts : List A) (all : ∀ a, a ∈ acts) :
    Fits (fun c => (v c, fun q => read q c)) ok ↔
    ∀ xs : List C, xs.length ≤ acts.length →
      Uniform v (fun c => c ∈ xs) → Conflict ok (fun c => c ∈ xs) →
      Splits read (fun c => c ∈ xs) := by
  rw [library_iff]
  constructor
  · exact fun h _ _ => h _
  · intro h s u bad
    obtain ⟨xs,le,sub,conflict⟩ := small_witness ok s acts all bad
    obtain ⟨q,x,y,hx,hy,ne⟩ := h xs le
      (fun x y hx hy => u x y (sub x hx) (sub y hy)) conflict
    exact ⟨q,x,y,sub x hx,sub y hy,ne⟩

/-- Tight for every n ≥ 2. Case i forbids exactly action i. All smaller
    panels pass, and every single case has an admissible alternative. -/
theorem full_order (n : Nat) (hn : 2 ≤ n) :
    let ok := fun i a : Fin n => i ≠ a
    (∀ i, ∃ a, ok i a) ∧ Conflict ok (fun _ => True) ∧
    (∀ s, (∃ i, ¬s i) → ¬ Conflict ok s) := by
  dsimp
  refine ⟨?_,?_,?_⟩
  · intro i
    by_cases h : i.val = 0
    · exact ⟨⟨1,by omega⟩,by intro e; have := congrArg Fin.val e; simp [h] at this⟩
    · exact ⟨⟨0,by omega⟩,fun e => h (congrArg Fin.val e)⟩
  · rintro ⟨a,h⟩
    exact h a trivial rfl
  · rintro s ⟨i,hi⟩ bad
    exact bad ⟨i, fun c hc e => hi (e ▸ hc)⟩

/-- Any nonempty finite list of named decisions can be defeated by
    one more option if admissibility for unnamed actions is unconstrained. -/
theorem extra_option (v : C → O) (ok : C → A → Prop) :
    Fits v (fun c (a : Option A) => match a with
      | none => True
      | some x => ok c x) :=
  ⟨fun _ => none, fun _ => trivial⟩

/-- Without finite actions even the existence of a finite witness can fail.
    At case i any action ≥ i is allowed. -/
theorem no_finite_witness :
    Conflict (fun i a : Nat => i ≤ a) (fun _ => True) ∧
    ∀ xs : List Nat, ¬ Conflict (fun i a => i ≤ a) (fun i => i ∈ xs) := by
  constructor
  · rintro ⟨a,h⟩
    have := h (a+1) trivial
    omega
  · intro xs bad
    apply bad
    clear bad
    induction xs with
    | nil => exact ⟨0,by simp⟩
    | cons x xs ih =>
      obtain ⟨a,ha⟩ := ih
      refine ⟨max x a,?_⟩
      intro i hi
      rcases List.mem_cons.mp hi with rfl | h
      · exact Nat.le_max_left _ _
      · exact Nat.le_trans (ha i h) (Nat.le_max_right _ _)

end BlindSpot
