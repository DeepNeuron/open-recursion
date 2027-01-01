import Init

/- ANABASIS-025. Origins have already been grouped by identity.
   No distribution over machines or independence of failures is assumed. -/
namespace Grounding
variable {O W T : Type}

/-- A candidate law survives if some deletion of at most r origins
    leaves every retained record explainable. -/
def Survives (ids : List O) (ok : O → Prop) (r : Nat) :=
  ∃ dropped : List O, dropped.length ≤ r ∧
    ∀ i ∈ ids, i ∉ dropped → ok i

noncomputable def misses (ids : List O) (ok : O → Prop) : List O := by
  classical
  exact ids.filter fun i => decide (¬ ok i)

theorem mem_misses {ids : List O} {ok : O → Prop} {i : O} :
    i ∈ misses ids ok ↔ i ∈ ids ∧ ¬ok i := by
  classical
  simp [misses]

theorem subset_length {xs ys : List O} (nd : xs.Nodup) (sub : xs ⊆ ys) :
    xs.length ≤ ys.length := by
  classical
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨apart, tail⟩ := List.nodup_cons.mp nd
    have hx := sub (List.mem_cons_self ..)
    have rest : xs ⊆ ys.erase x := by
      intro a ha
      have ne : a ≠ x := by intro eq; subst a; exact apart ha
      exact (List.mem_erase_of_ne ne).mpr (sub (List.mem_cons_of_mem _ ha))
    have h := ih tail rest
    rw [List.length_erase_of_mem hx] at h
    have hy : ys.length ≠ 0 := by intro e; simp [List.length_eq_zero_iff.mp e] at hx
    simp only [List.length_cons]
    omega

theorem repair_iff {ids : List O} (distinct : ids.Nodup) (ok : O → Prop) (r : Nat) :
    Survives ids ok r ↔ (misses ids ok).length ≤ r := by
  constructor
  · rintro ⟨drop, bound, safe⟩
    have sub : misses ids ok ⊆ drop := by
      intro i hi
      obtain ⟨mem, bad⟩ := mem_misses.mp hi
      exact Classical.byContradiction fun h => bad (safe i mem h)
    have nd : (misses ids ok).Nodup := by
      unfold misses
      exact distinct.sublist List.filter_sublist
    exact Nat.le_trans (subset_length nd sub) bound
  · intro h
    exact ⟨_, h, fun i hi retain => Classical.byContradiction fun bad =>
      retain (mem_misses.mpr ⟨hi, bad⟩)⟩

/-- Minimize the number of incompatible origins over eligible laws.
    One past the archive length denotes no eligible law. -/
noncomputable def price (ids : List O) (ok : W → O → Prop) (eligible : W → Prop) :
    List W → Nat
  | [] => ids.length + 1
  | w :: ws => by
    classical
    exact if eligible w then min (misses ids (ok w)).length (price ids ok eligible ws)
          else price ids ok eligible ws

theorem price_le {ids : List O} (nd : ids.Nodup) (ok : W → O → Prop)
    (eligible : W → Prop) (ws : List W) {r : Nat} (bound : r ≤ ids.length) :
    price ids ok eligible ws ≤ r ↔
      ∃ w ∈ ws, eligible w ∧ Survives ids (ok w) r := by
  classical
  induction ws with
  | nil => simp [price]; omega
  | cons w ws ih =>
    rw [price]
    have split : (∃ v ∈ w :: ws, eligible v ∧ Survives ids (ok v) r) ↔
        (eligible w ∧ Survives ids (ok w) r) ∨ ∃ v ∈ ws, eligible v ∧ Survives ids (ok v) r := by
      simp only [List.mem_cons, or_and_right, exists_or, exists_eq_left]
    rw [split, ← ih]
    by_cases h : eligible w
    · simp only [if_pos h, h, if_true, true_and, repair_iff nd]
      by_cases m : (misses ids (ok w)).length ≤ price ids ok eligible ws
      · rw [Nat.min_eq_left m]; omega
      · rw [Nat.min_eq_right (Nat.le_of_not_le m)]; omega
    · simp [h]

variable (ws : List W) (ids : List O) (ok : W → O → Prop)
  (target : W → T → Prop) (event : T → Prop)

/-- Reject empty evidence classes before making a universal claim. -/
def Certified (r : Nat) :=
  (∃ w ∈ ws, (∃ t, target w t) ∧ Survives ids (ok w) r) ∧
  ∀ w ∈ ws, Survives ids (ok w) r → ∀ t, target w t → event t

theorem threshold (nd : ids.Nodup) {r : Nat} (bound : r ≤ ids.length) :
    Certified ws ids ok target event r ↔
    price ids ok (fun w => ∃ t, target w t) ws ≤ r ∧
    r < price ids ok (fun w => ∃ t, target w t ∧ ¬event t) ws := by
  rw [price_le nd ok _ ws bound, ← Nat.not_le, price_le nd ok _ ws bound]
  constructor
  · rintro ⟨feas, all⟩
    refine ⟨feas, ?_⟩
    rintro ⟨w, hw, ⟨t, ht, miss⟩, keep⟩
    exact miss (all w hw keep t ht)
  · rintro ⟨feas, none⟩
    exact ⟨feas, fun w hw keep t ht => Classical.byContradiction fun miss =>
      none ⟨w, hw, ⟨t, ht, miss⟩, keep⟩⟩

theorem weaken {a b : O → Prop} {r : Nat} (h : Survives ids a r)
    (larger : ∀ i, a i → b i) : Survives ids b r := by
  obtain ⟨drop, bound, safe⟩ := h
  exact ⟨drop, bound, fun i hi keep => larger i (safe i hi keep)⟩

theorem all_faulty (ok' : O → Prop) : Survives ids ok' ids.length :=
  ⟨ids, Nat.le_refl _, fun _ hi h => (h hi).elim⟩


variable {E S O : Type}

/-- A law fixes a reset state and a set of available lanes. Physical
    legality of the actual trace is independent of unused hardware. -/
def Explains (legal : S → List E → S → Prop) (start : S) (graph : E → Prop)
    (report : S) := ∃ path, legal start path report ∧ ∀ e ∈ path, graph e

/-- With unrestricted hardware, an archive of positive endpoint records
    cannot establish absence of even one lane. Keep the same start,
    explanations and deletion set and enable the queried lane. -/
theorem no_absence (legal : S → List E → S → Prop) (start : S) (graph : E → Prop)
    (ids : List O) (reports : O → S) (r : Nat) (lane : E)
    (survives : Survives ids (fun i => Explains legal start graph (reports i)) r) :
    ∃ g : E → Prop, g lane ∧ (∀ e, graph e → g e) ∧
      Survives ids (fun i => Explains legal start g (reports i)) r := by
  refine ⟨fun e => graph e ∨ e = lane, Or.inr rfl, fun _ h => Or.inl h, ?_⟩
  apply weaken ids survives
  rintro i ⟨path, run, available⟩
  exact ⟨path, run, fun e he => Or.inl (available e he)⟩

/-- Drop only the shared-start assumption for the target. Every surviving
    archive law then extends to an empty target path, even on a fixed graph. -/
theorem independent_reset (legal : S → List E → S → Prop)
    (idle : ∀ state, legal state [] state) (graph : E → Prop)
    (ids : List O) (reports : O → S) (r : Nat) (final : S)
    (feasible : ∃ x, Survives ids (fun i => Explains legal x graph (reports i)) r) :
    ∃ x y path, Survives ids (fun i => Explains legal x graph (reports i)) r ∧
      legal y path final ∧ (∀ e ∈ path, graph e) ∧ path = [] := by
  obtain ⟨start, h⟩ := feasible
  exact ⟨start, final, [], h, idle final, by simp, rfl⟩

#print axioms repair_iff
#print axioms threshold
#print axioms no_absence
#print axioms independent_reset
#print axioms all_faulty
end Grounding
