import Flow

namespace Actuality
variable {V : Type} [DecidableEq V]

/-- Chronological trace, specified from the last step. The source held
    a token immediately before the step. Removing the lane prevents reuse. -/
inductive Runs (cap : V → Int) : (V → Int) → (V → Int) →
    List (Lane V) → List (Lane V) → Prop
  | idle {x es} (lo : ∀ v, 0 ≤ x v) (hi : ∀ v, x v ≤ cap v) :
      Runs cap x x es []
  | step {x f es tr} (e : Lane V) (lane : e ∈ es)
      (lo : ∀ v, 0 ≤ f v) (stock : 0 < undo f e e.1)
      (past : Runs cap x (undo f e) (es.erase e) tr) :
      Runs cap x f es (tr ++ [e])

variable {cap x f : V → Int} {es tr : List (Lane V)} {e : Lane V}
variable (vs : Sites V)

theorem Runs.conserves (run : Runs cap x f es tr) :
    tally x vs.nodes = tally f vs.nodes := by
  induction run with
  | idle => rfl
  | @step f es tr e _ _ _ _ ih =>
    have h := shift vs (undo f e) f e.1 e.2 1 1 (fun _ => rfl)
    omega

theorem Runs.sound (run : Runs cap x f es tr) : Pass vs cap f es := by
  induction run with
  | @idle es lo hi =>
    intro s
    have a := nonneg vs.nodes (mass cap x s) (by
      intro v; have := hi v; unfold mass; split <;> omega)
    have b := nonneg es (hit s) (by intro e; unfold hit; split <;> omega)
    unfold slack; omega
  | @step f es tr e mem _ _ _ ih =>
    intro s
    obtain ⟨a,b,_,eq,er⟩ := List.exists_erase_eq mem
    have h := ih s
    rw [er, undoSlack, ← eq] at h
    unfold hit at h; split at h <;> omega

theorem complete {f : V → Int} {es : List (Lane V)} (bounds : ∀ v, 0 ≤ cap v) (lo : ∀ v, 0 ≤ f v)
    (ok : Pass vs cap f es) : ∃ x tr, Runs cap x f es tr := by
  by_cases ready : ∀ v, f v ≤ cap v
  · exact ⟨f, [], .idle lo ready⟩
  obtain ⟨d, over⟩ : ∃ d, cap d < f d := by
    apply Classical.byContradiction
    intro none
    exact ready fun d => Int.le_of_not_gt fun h => none ⟨d,h⟩
  obtain ⟨u, hu, avoid⟩ := lastArrival vs cap f es ok d over
  have positive : 0 < f d := by have := bounds d; omega
  have lo' : ∀ v, 0 ≤ undo f (u,d) v := by
    intro v
    have := lo v
    by_cases a : v = u <;> by_cases b : v = d <;>
      simp [undo, point, a, b] at * <;> omega
  have stock : 0 < undo f (u,d) u := by
    have := lo u
    by_cases a : u = d <;> simp [undo, point, a] <;> omega
  have next : Pass vs cap (undo f (u,d)) (es.erase (u,d)) := by
    intro s
    obtain ⟨a,b,_,eq,er⟩ := List.exists_erase_eq hu
    rw [er, undoSlack, ← eq]
    have := ok s
    by_cases tight : slack vs cap f es s = 0
    · cases h : s d with
      | true => simp [hit, h, tight]
      | false => simp [hit, h, avoid s tight h, tight]
    · unfold hit; split <;> omega
  obtain ⟨x,tr,past⟩ := complete bounds lo' next
  exact ⟨_,_, .step (u,d) hu lo stock past⟩
termination_by es.length
decreasing_by
  rw [List.length_erase_of_mem hu]
  have : es ≠ [] := by intro h; simp [h] at hu
  cases es <;> simp_all

theorem feasible_iff (bounds : ∀ v, 0 ≤ cap v) (lo : ∀ v, 0 ≤ f v) :
    (∃ x tr, Runs cap x f es tr) ↔ Pass vs cap f es := by
  constructor
  · rintro ⟨_,_,r⟩; exact r.sound vs
  · exact complete vs bounds lo

theorem Runs.used (run : Runs cap x f es tr) (h : e ∈ tr) : e ∈ es := by
  induction run with
  | idle => simp at h
  | step _ lane _ _ _ ih =>
    rcases List.mem_append.mp h with mem | mem
    · exact List.mem_of_mem_erase (ih mem)
    · simp at mem; subst_vars; exact lane

theorem Runs.omitLane (run : Runs cap x f es tr) (absent : e ∉ tr) :
    Runs cap x f (es.erase e) tr := by
  induction run with
  | idle lo hi => exact .idle lo hi
  | step a mem lo stock _ ih =>
    simp at absent
    refine .step a ((List.mem_erase_of_ne (Ne.symm absent.2)).mpr mem) lo stock ?_
    rw [List.erase_comm]
    exact ih absent.1

theorem restore (absent : e ∉ tr) (run : Runs cap x f (es.erase e) tr) :
    Runs cap x f es tr := by
  generalize h : es.erase e = smaller at run
  induction run generalizing es with
  | idle lo hi => exact .idle lo hi
  | step a mem lo stock _ ih =>
    simp at absent
    rw [← h] at mem
    refine .step a (List.mem_of_mem_erase mem) lo stock (ih absent.1 ?_)
    rw [List.erase_comm, h]

/-- In a feasible simple network, the same directed lane occurs in every
    legal history exactly when some tight cut admits it as an arrival. -/
theorem forced_iff (bounds : ∀ v, 0 ≤ cap v) (lo : ∀ v, 0 ≤ f v)
    (ok : Pass vs cap f es) (simple : es.Nodup) (mem : e ∈ es) :
    (∀ x tr, Runs cap x f es tr → e ∈ tr) ↔
      ∃ s, slack vs cap f es s = 0 ∧ hit s e = 1 := by
  obtain ⟨a,b,_,eq,er⟩ := List.exists_erase_eq mem
  have diff (s) : slack vs cap f es s = slack vs cap f (es.erase e) s + hit s e := by
    rw [er, eq, dropLane]
  constructor
  · intro must
    apply Classical.byContradiction
    intro none
    have reduced : Pass vs cap f (es.erase e) := by
      intro s
      have h := diff s
      have := ok s
      have excl : ¬(slack vs cap f es s = 0 ∧ hit s e = 1) := fun p => none ⟨s,p⟩
      have range : hit s e = 0 ∨ hit s e = 1 := by unfold hit; split <;> simp
      omega
    obtain ⟨start,path,r⟩ := complete vs bounds lo reduced
    have miss : e ∉ path := fun he => simple.not_mem_erase (r.used he)
    exact miss (must _ _ (restore miss r))
  · rintro ⟨s,tight,enter⟩ start path r
    apply Classical.byContradiction
    intro miss
    have := (r.omitLane miss).sound vs s
    have := diff s
    omega

/-- Conditional on the model covering the actual episode, a tight cut
    certifies an event in that episode without selecting its history. -/
theorem actual (world : Runs cap x f es tr) (mem : e ∈ es)
    (s : Cut V) (tight : slack vs cap f es s = 0) (enter : hit s e = 1) :
    e ∈ tr := by
  apply Classical.byContradiction
  intro miss
  have h := (world.omitLane miss).sound vs s
  obtain ⟨a,b,_,eq,er⟩ := List.exists_erase_eq mem
  rw [er] at h
  rw [eq, dropLane] at tight
  omega

/-- Apply this only after feasibility has been checked. If the final
    state is itself an allowed start, it always admits a static display. -/
theorem movement_iff (lo : ∀ v, 0 ≤ f v) :
    (∀ start path, Runs cap start f es path → path ≠ []) ↔ ∃ v, cap v < f v := by
  constructor
  · intro all
    apply Classical.byContradiction
    intro none
    have hi : ∀ v, f v ≤ cap v := fun v => Int.le_of_not_gt fun h => none ⟨v,h⟩
    exact all _ _ (.idle lo hi) rfl
  · rintro ⟨v,h⟩ start path run
    cases run with
    | idle _ hi => have := hi v; omega
    | step => simp

/-- Even an arbitrary encoding of all final counts cannot distinguish
    two runs with the same permitted endpoint and different occurrence. -/
theorem noDecoder {Y : Type} (observe : (V → Int) → Y)
    (lo : ∀ v, 0 ≤ f v) (hi : ∀ v, f v ≤ cap v)
    (moved : Runs cap x f es tr) (nonempty : tr ≠ []) :
    ¬ ∃ decode : Y → Prop, ∀ start path, Runs cap start f es path →
      (decode (observe f) ↔ path ≠ []) := by
  rintro ⟨_, correct⟩
  exact (correct _ _ (.idle lo hi)).mp ((correct _ _ moved).mpr nonempty) rfl

/-- The same start AND endpoint admit silence and a round trip. -/
theorem roundTrip :
    Runs (fun _ : Bool => 1) (fun _ => 1) (fun _ => 1)
      [(false,true),(true,false)] [(false,true),(true,false)] := by
  refine Runs.step (tr := [(false,true)]) (true,false) (by decide)
    (by decide) (by decide) ?_
  refine Runs.step (tr := []) (false,true) (by decide) (by decide) (by decide) ?_
  have cancel : undo (undo (fun _ : Bool => 1) (true,false)) (false,true) =
      (fun _ => 1) := by funext v; cases v <;> decide
  rw [cancel]
  exact .idle (by decide) (by decide)

#print axioms Runs.conserves
#print axioms feasible_iff
#print axioms forced_iff
#print axioms actual
#print axioms movement_iff
#print axioms noDecoder
#print axioms roundTrip
end Actuality
