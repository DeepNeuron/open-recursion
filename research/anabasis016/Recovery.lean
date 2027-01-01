import Std

/- A trace records whether two historical responses differed. Neither the
   topology nor the retained sites may depend on the hidden responses. -/
namespace Recovery

variable {V E : Type}
abbrev Past (V : Type) := V → Bool
abbrev Graph (V E : Type) := E → V × V

def trace (g : Graph V E) (h : Past V) (e : E) : Bool :=
  h (g e).1 != h (g e).2

def agrees (keep : V → Prop) (h k : Past V) : Prop :=
  ∀ i, keep i → h i = k i

def fits (g : Graph V E) (m t : Nat) (h : Past V) (obs : E → Option Bool) : Prop :=
  ∃ lost bad : List E, lost.length ≤ m ∧ bad.length ≤ t ∧
    (∀ e, obs e = none ↔ e ∈ lost) ∧
    ∀ e, e ∉ lost → e ∉ bad → obs e = some (trace g h e)

def unique (g : Graph V E) (keep : V → Prop) (m t : Nat) : Prop :=
  ∀ h k obs, agrees keep h k → fits g m t h obs → fits g m t k obs → h = k

-- Listing a boundary with repetitions cannot make it cheaper to cover.
def exposed (g : Graph V E) (keep : V → Prop) (n : Nat) : Prop :=
  ∀ s : Past V, (∀ i, keep i → s i = false) → (∃ i, s i = true) →
    ∀ edges : List E, (∀ e, trace g s e = true → e ∈ edges) → n < edges.length

theorem splitCover (xs : List E) (m t : Nat) (h : xs.length ≤ m + 2*t) :
    ∃ l a b : List E, l.length ≤ m ∧ a.length ≤ t ∧ b.length ≤ t ∧ xs = l ++ a ++ b := by
  refine ⟨xs.take m, (xs.drop m).take t, (xs.drop m).drop t, ?_, ?_, ?_, ?_⟩
  · simp [Nat.min_le_left]
  · simp [Nat.min_le_left]
  · simp only [List.length_drop]
    omega
  · rw [List.append_assoc, List.take_append_drop, List.take_append_drop]

theorem crossed (g : Graph V E) (h k : Past V) (e : E) :
    trace g (fun i => h i != k i) e = true ↔ trace g h e ≠ trace g k e := by
  simp only [trace]
  cases h (g e).1 <;> cases h (g e).2 <;> cases k (g e).1 <;> cases k (g e).2 <;> decide

theorem sufficient {g : Graph V E} {keep : V → Prop} {m t : Nat}
    (cut : exposed g keep (m + 2*t)) : unique g keep m t := by
  intro h k obs same p q
  obtain ⟨l, a, ml, ta, blank, good⟩ := p
  obtain ⟨r, b, _, tb, blank', good'⟩ := q
  funext i
  apply Classical.byContradiction; intro different
  have bound := cut (fun j => h j != k j) (fun j hj => by simp [same j hj])
    ⟨i, by simp [different]⟩ (l ++ a ++ b) (by
      intro e he
      rw [crossed] at he
      apply Classical.byContradiction; intro outside
      simp only [List.mem_append, not_or] at outside
      have hr : e ∉ r := fun er => outside.1.1 ((blank e).mp ((blank' e).mpr er))
      exact he (Option.some.inj ((good e outside.1.1 outside.1.2).symm.trans
        (good' e hr outside.2))))
  simp only [List.length_append] at bound
  omega

-- If a cut is too small, split its visible differences between two
-- possible histories. They induce exactly the same received observation.
theorem necessary {g : Graph V E} {keep : V → Prop} {m t : Nat}
    (u : unique g keep m t) : exposed g keep (m + 2*t) := by
  classical
  intro s fixed nonempty edges cover
  apply Classical.byContradiction; intro h
  obtain ⟨l,a,b,ml,ta,tb,rfl⟩ := splitCover edges m t (Nat.le_of_not_lt h)
  let z : Past V := fun _ => false
  let obs := fun e => if e ∈ l then none else some (if e ∈ a then trace g s e else false)
  have blank : ∀ e, obs e = none ↔ e ∈ l := by
    intro e
    by_cases he : e ∈ l <;> simp [obs, he]
  have hz : fits g m t z obs := by
    refine ⟨l,a,ml,ta,blank,?_⟩
    intro e el ea
    simp [obs, el, ea, trace, z]
  have hs : fits g m t s obs := by
    refine ⟨l,b,ml,tb,blank,?_⟩
    intro e el eb
    by_cases ea : e ∈ a
    · simp [obs, el, ea]
    · have no : trace g s e ≠ true := by
        intro he
        have mem := cover e he
        simp [el,ea,eb] at mem
      simp [obs, el, ea, Bool.eq_false_iff.mpr no]
  have eq := u s z obs fixed hs hz
  obtain ⟨i,hi⟩ := nonempty
  rw [eq] at hi
  contradiction

theorem criterion (g : Graph V E) (keep : V → Prop) (m t : Nat) :
    unique g keep m t ↔ exposed g keep (m + 2*t) :=
  ⟨necessary, sufficient⟩

def retained (keep : V → Prop) (h : Past V) : {i // keep i} → Bool := fun i => h i.val

def recovers (g : Graph V E) (keep : V → Prop) (m t : Nat) :=
  ∃ read : ({i // keep i} → Bool) → (E → Option Bool) → Past V,
    ∀ h obs, fits g m t h obs → read (retained keep h) obs = h

-- Classical existence on an arbitrary graph. The finite decoder enumerates.
theorem decoder (g : Graph V E) (keep : V → Prop) (m t : Nat) :
    recovers g keep m t ↔ exposed g keep (m + 2*t) := by
  classical
  rw [← criterion]
  constructor
  · rintro ⟨read,correct⟩ h k obs agree p q
    have eq : retained keep h = retained keep k := funext fun i => agree i.val i.property
    exact (correct h obs p).symm.trans (by rw [eq, correct k obs q])
  · intro un
    let candidate := fun a obs h => retained keep h = a ∧ fits g m t h obs
    refine ⟨fun a obs => if ex : ∃ h, candidate a obs h then Classical.choose ex
                        else fun _ => false, ?_⟩
    intro h obs p
    have ex : ∃ k, candidate (retained keep h) obs k := ⟨h,rfl,p⟩
    simp only [dif_pos ex]
    obtain ⟨eq,q⟩ := Classical.choose_spec ex
    exact un _ _ obs (fun i hi => congrFun eq ⟨i,hi⟩) q p

def drift (past now : Past V) : Prop :=
  past = now ∨ ∃ i, ∀ j, j ≠ i → past j = now j

-- Even the whole present state can fail as a record of the past.
theorem driftBarrier {O : Type} (keep : V → Prop) (observe : Past V → O)
    (omitted : ∃ i, ¬keep i) :
    ¬ ∃ read : ({i // keep i} → Bool) → O → Past V,
        ∀ h now, drift h now → read (retained keep h) (observe now) = h := by
  classical
  obtain ⟨i,hi⟩ := omitted
  rintro ⟨read,correct⟩
  let z : Past V := fun _ => false
  let s : Past V := fun j => decide (j = i)
  have eq : retained keep s = retained keep z := by
    funext j
    have ne : j.val ≠ i := fun e => hi (e ▸ j.property)
    simp [retained, s, z, ne]
  have two := correct s z (.inr ⟨i,fun j hj => by simp [s,z,hj]⟩)
  rw [eq, correct z z (.inl rfl)] at two
  have impossible := congrFun two i
  simp [z,s] at impossible

end Recovery

#print axioms Recovery.decoder
#print axioms Recovery.driftBarrier
