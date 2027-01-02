import Init

/-! GAIA-MI. Complete replacement with role-specific drift. Newest round first.
A role index persists. Its occupant is local to one generation. -/

namespace Gaia.Inheritance

structure Member where
  generation : Nat
  role : Nat

theorem turnover {i j : Nat} (different : i ≠ j) (r s : Nat) :
    Member.mk i r ≠ Member.mk j s := by
  intro eq
  exact different (congrArg Member.generation eq)

structure Round where
  renewed : List Nat
  drift : Nat

abbrev Roles := List Nat

def outside (s r : Roles) : Roles := s.filter fun i => decide (i ∉ r)

theorem mem_out {i : Nat} {s r : Roles} :
    i ∈ outside s r ↔ i ∈ s ∧ i ∉ r := by simp [outside]

theorem out_sub (s r : Roles) : outside s r ⊆ s := List.filter_sublist.subset

theorem distinct_out {s : Roles} (hs : s.Nodup) (r : Roles) :
    (outside s r).Nodup := hs.sublist List.filter_sublist

theorem size_le {a b : Roles} (ha : a.Nodup) (ab : a ⊆ b) :
    a.length ≤ b.length := by
  induction a generalizing b with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hx, hd⟩ := List.nodup_cons.mp ha
    have mem : x ∈ b := ab (by simp)
    have sub : xs ⊆ b.erase x := by
      intro y hy
      have ne : y ≠ x := by rintro rfl; contradiction
      exact (List.mem_erase_of_ne ne).mpr (ab (List.mem_cons_of_mem _ hy))
    have bound := ih hd sub
    rw [List.length_erase_of_mem mem] at bound
    cases b with
    | nil => simp at mem
    | cons => simp_all

theorem enough {s : Roles} (hs : s.Nodup) (r : Roles) :
    s.length ≤ (outside s r).length + r.length := by
  rw [← List.length_append]
  apply size_le hs
  intro x hx
  by_cases hr : x ∈ r
  · exact List.mem_append.mpr (.inr hr)
  exact List.mem_append.mpr (.inl (mem_out.mpr ⟨hx, hr⟩))

/-- A witness assigns each surviving lapse to the round that introduced it.
Lapses erased before the final vote can be omitted, since drift is optional.
No role is charged twice and no lapse can cross a renewal of its role. -/
inductive Survives : List Round → Roles → Prop
  | start : Survives [] []
  | add {h : List Round} {r : Round} {old fresh : Roles} :
      Survives h old → fresh.length ≤ r.drift → (fresh ++ old).Nodup →
      (∀ i ∈ fresh ++ old, i ∉ r.renewed) → Survives (r :: h) (fresh ++ old)

/-- Evaluate only roles still relevant to the final vote. -/
def peak : List Round → Roles → Nat
  | [], _ => 0
  | r :: h, s =>
    let free := outside s r.renewed
    min free.length (r.drift + peak h free)

theorem upper {h : List Round} {b s : Roles} (run : Survives h b) (sub : b ⊆ s) :
    b.length ≤ peak h s := by
  induction run generalizing s with
  | start => simp
  | @add h r old fresh _ cost nd free ih =>
    have avail : fresh ++ old ⊆ outside s r.renewed := by
      intro i hi
      exact mem_out.mpr ⟨sub hi, free i hi⟩
    have cap := size_le nd avail
    have prev := ih (s := outside s r.renewed) (fun _ hx =>
      avail (List.mem_append.mpr (.inr hx)))
    simp only [peak, List.length_append] at *
    omega

theorem attained (h : List Round) (s : Roles) (hs : s.Nodup) :
    ∃ b, Survives h b ∧ b ⊆ s ∧ b.length = peak h s := by
  induction h generalizing s with
  | nil => exact ⟨[], .start, by simp, rfl⟩
  | cons r h ih =>
    let free := outside s r.renewed
    have distinct : free.Nodup := distinct_out hs _
    obtain ⟨old, past, sub, len⟩ := ih free distinct
    let fresh := (outside free old).take r.drift
    have localSub : fresh ++ old ⊆ free := by
      intro i hi
      rcases List.mem_append.mp hi with hnew | hold
      · exact (mem_out.mp (List.mem_of_mem_take hnew)).1
      · exact sub hold
    have oldND : old.Nodup := by
      cases past with
      | start => simp
      | add _ _ nd _ => exact nd
    have nd : (fresh ++ old).Nodup := by
      apply List.pairwise_append.mpr
      refine ⟨List.Pairwise.take (distinct_out distinct old), oldND, ?_⟩
      intro i hi j hj eq
      exact (mem_out.mp (List.mem_of_mem_take hi)).2 (eq.symm ▸ hj)
    have cost : fresh.length ≤ r.drift := by simp only [fresh, List.length_take]; omega
    have valid : Survives (r :: h) (fresh ++ old) :=
      .add past cost nd (fun _ hi => (mem_out.mp (localSub hi)).2)
    have incl := List.Subset.trans localSub (out_sub s r.renewed)
    refine ⟨_, valid, incl, Nat.le_antisymm (upper valid incl) ?_⟩
    have supply := enough distinct old
    change min free.length (r.drift + peak h free) ≤ (fresh ++ old).length
    rw [List.length_append, show fresh.length = min r.drift (outside free old).length
      from List.length_take]
    omega

/-- Assume responsive roles vote the current choice. Lapsed roles may vote
either way. Zero such votes and all such votes are both feasible. -/
def Gentle (h : List Round) (s : Roles) (quota : Nat) : Prop :=
  ∀ b, Survives h b → b ⊆ s → ∀ yes, yes ≤ b.length →
    yes < quota ∧ quota ≤ s.length - b.length + yes

theorem gentle_iff (h : List Round) (s : Roles) (hs : s.Nodup) (q : Nat) :
    Gentle h s q ↔ peak h s < q ∧ q + peak h s ≤ s.length := by
  constructor
  · intro good
    obtain ⟨b, run, sub, len⟩ := attained h s hs
    have refuse := (good b run sub b.length (Nat.le_refl _)).1
    have request := (good b run sub 0 (Nat.zero_le _)).2
    omega
  · intro bounds b run sub yes votes
    have limit := upper run sub
    omega

theorem some_quota (h : List Round) (s : Roles) (hs : s.Nodup) :
    (∃ q, Gentle h s q) ↔ 2 * peak h s < s.length := by
  constructor
  · rintro ⟨q, good⟩
    have bounds := (gentle_iff h s hs q).mp good
    omega
  · intro slack
    refine ⟨peak h s + 1, (gentle_iff h s hs _).mpr ?_⟩
    omega


/-- With at most one renewal and one possible lapse at every handoff,
an adversary can keep k lapses alive as soon as there are k+1 roles. -/
theorem narrow (k : Nat) (h : List Round) (s : Roles)
    (scheme : ∀ r ∈ h, r.renewed.length ≤ 1 ∧ r.drift = 1)
    (time : k ≤ h.length) (room : k + 1 ≤ s.length) (hs : s.Nodup) :
    k ≤ peak h s := by
  induction k generalizing h s with
  | zero => omega
  | succ k ih =>
    cases h with
    | nil => simp at time
    | cons r h =>
      obtain ⟨width, rate⟩ := scheme r (by simp)
      have left := enough hs r.renewed
      have small := ih h (outside s r.renewed)
        (fun a ha => scheme a (List.mem_cons_of_mem _ ha))
        (by simp at time; omega) (by omega) (distinct_out hs _)
      simp only [peak]
      omega

def seven : Roles := [0, 1, 2, 3, 4, 5, 6]

theorem one_fails (h : List Round)
    (scheme : ∀ r ∈ h, r.renewed.length ≤ 1 ∧ r.drift = 1)
    (time : 4 ≤ h.length) : ¬ ∃ q, Gentle h seven q := by
  rw [some_quota h seven (by decide)]
  have bad := narrow 4 h seven scheme time (by decide) (by decide)
  have len : seven.length = 7 := rfl
  omega

/-- Each block checks two consecutive roles on the ring. -/
def pair (i : Nat) : Round := ⟨[i % 7, (i + 1) % 7], 1⟩

def rotate : Nat → List Round
  | 0 => []
  | n + 1 => pair (2 * n) :: rotate n

theorem pair_period (i j : Nat) : pair (i + j) = pair (i % 7 + j) := by
  simp only [pair, Nat.add_mod, Nat.mod_mod]

def remainder (i : Nat) :=
  outside (outside (outside (outside seven (pair (i + 6)).renewed)
    (pair (i + 4)).renewed) (pair (i + 2)).renewed) (pair i).renewed

theorem four_cover (i : Nat) : remainder i = [] := by
  have finite : ∀ j : Fin 7, remainder j.val = [] := by decide
  have eq : pair i = pair (i % 7) := by simpa using pair_period i 0
  have check := finite ⟨i % 7, Nat.mod_lt _ (by decide)⟩
  unfold remainder at *
  rw [pair_period i 6, pair_period i 4, pair_period i 2, eq]
  exact check

theorem four_suffice (i : Nat) (past : List Round) :
    peak (pair (i + 6) :: pair (i + 4) :: pair (i + 2) :: pair i :: past) seven ≤ 3 := by
  have covered := four_cover i
  unfold remainder at covered
  simp only [peak, covered, List.length_nil, Nat.zero_min]
  have one : ∀ j, (pair j).drift = 1 := fun _ => rfl
  simp only [one]
  omega

theorem rotating_bound (n : Nat) : peak (rotate n) seven ≤ 3 := by
  match n with
  | 0 | 1 | 2 | 3 => decide
  | n + 4 =>
    simp only [rotate, Nat.mul_add, Nat.mul_succ]
    exact four_suffice (2 * n) (rotate n)

theorem rotating_gentle (n : Nat) : Gentle (rotate n) seven 4 := by
  rw [gentle_iff _ _ (by decide)]
  have len : seven.length = 7 := rfl
  have bound := rotating_bound n
  omega

def fixed (n : Nat) := List.replicate n (pair 0)

theorem same_effort :
    peak (fixed 4) seven = 4 ∧ peak (rotate 4) seven = 3 := by decide

theorem renewed_too_late :
    (¬ ∃ q, Gentle (fixed 4) seven q) ∧ Gentle (⟨seven, 1⟩ :: fixed 4) seven 4 := by
  rw [some_quota _ _ (by decide), gentle_iff _ _ (by decide)]
  decide

theorem fast_drift :
    ¬ ∃ q, Gentle [⟨[2, 3], 2⟩, ⟨[0, 1], 2⟩] seven q := by
  rw [some_quota _ _ (by decide)]
  decide


/-- Any deterministic action based solely on the total yes count. Same
available care, with a present refusal or a present request respectively. -/
def Responsive (h : List Round) (s : Roles) (act : Nat → Bool) : Prop :=
  ∀ b, Survives h b → b ⊆ s → ∀ yes, yes ≤ b.length →
    act yes = false ∧ act (s.length - b.length + yes) = true

/-- Nonmonotone vote-count rules cannot improve the threshold. At the
boundary, the same tally can describe opposite present choices. -/
theorem anonymous_iff (h : List Round) (s : Roles) (hs : s.Nodup) :
    (∃ act, Responsive h s act) ↔ 2 * peak h s < s.length := by
  constructor
  · rintro ⟨act, ok⟩
    obtain ⟨b, run, sub, len⟩ := attained h s hs
    by_cases small : 2 * peak h s < s.length
    · exact small
    have care := (ok b run sub 0 (by omega)).2
    have stop := (ok b run sub (s.length - b.length) (by omega)).1
    simp [stop] at care
  · intro safe
    obtain ⟨q, good⟩ := (some_quota h s hs).mpr safe
    refine ⟨fun votes => decide (q ≤ votes), ?_⟩
    intro b run sub yes le
    obtain ⟨no, deliver⟩ := good b run sub yes le
    simp [Nat.not_le.mpr no, deliver]

theorem one_fails_for_every_tally (h : List Round)
    (scheme : ∀ r ∈ h, r.renewed.length ≤ 1 ∧ r.drift = 1)
    (time : 4 ≤ h.length) : ¬ ∃ act, Responsive h seven act := by
  rw [anonymous_iff h seven (by decide), ← some_quota h seven (by decide)]
  exact one_fails h scheme time

/-- Scope check. A mechanism allowed to single out one known renewed role
can follow that role. This concentrates authority and evades the tally bound. -/
theorem trusted_role {r : Round} {h : List Round} {b : Roles}
    (run : Survives (r :: h) b) {i : Nat} (checked : i ∈ r.renewed)
    (vote : Nat → Bool) (choice : Bool)
    (honor : ∀ j, j ∉ b → vote j = choice) : vote i = choice := by
  apply honor
  cases run with
  | add _ _ _ clear => exact fun hi => clear i hi checked


/-- Forward dynamics. Drift can hit a role that already lapsed, or one
renewed in this same round. Roles outside the queried set are irrelevant. -/
inductive Trace : List Round → (Nat → Prop) → Prop
  | start : Trace [] (fun _ => False)
  | move {h : List Round} {r : Round} {bad : Nat → Prop} {fresh : Roles} :
      Trace h bad → fresh.length ≤ r.drift →
      Trace (r :: h) (fun i => (bad i ∨ i ∈ fresh) ∧ i ∉ r.renewed)

/-- Counting any distinct set of actual forward lapses obeys the same bound. -/
theorem trace_bound {h : List Round} {bad : Nat → Prop} {b s : Roles}
    (run : Trace h bad) (nd : b.Nodup) (sub : b ⊆ s)
    (actual : ∀ i ∈ b, bad i) : b.length ≤ peak h s := by
  induction run generalizing b s with
  | start =>
    cases b with
    | nil => simp
    | cons i _ => exact False.elim (actual i (by simp))
  | @move h r bad fresh _ cost ih =>
    have avail : b ⊆ outside s r.renewed := by
      intro i hi
      exact mem_out.mpr ⟨sub hi, (actual i hi).2⟩
    have cap := size_le nd avail
    have older : ∀ i ∈ outside b fresh, bad i := by
      intro i hi
      obtain ⟨hb, hf⟩ := mem_out.mp hi
      exact (actual i hb).1.resolve_right hf
    have prev := ih (distinct_out nd fresh) (List.Subset.trans (out_sub b fresh) avail) older
    have split := enough nd fresh
    simp only [peak]
    omega

/-- Conversely every surviving witness can be realized with no transient drift. -/
theorem realize {h : List Round} {b : Roles} (run : Survives h b) :
    ∃ bad, Trace h bad ∧ ∀ i, bad i ↔ i ∈ b := by
  induction run with
  | start => exact ⟨_, .start, by simp⟩
  | @add h r old fresh _ cost _ free ih =>
    obtain ⟨bad, trace, agree⟩ := ih
    refine ⟨_, .move trace cost, ?_⟩
    intro i
    constructor
    · rintro ⟨hi, _⟩
      exact List.mem_append.mpr (hi.imp_left (agree i).mp).symm
    · intro hi
      exact ⟨(List.mem_append.mp hi).symm.imp_left (agree i).mpr, free i hi⟩

theorem trace_attains (h : List Round) (s : Roles) (hs : s.Nodup) :
    ∃ bad b, Trace h bad ∧ b ⊆ s ∧ b.length = peak h s ∧
      b.Nodup ∧ ∀ i, bad i ↔ i ∈ b := by
  obtain ⟨b, run, sub, len⟩ := attained h s hs
  obtain ⟨bad, trace, agree⟩ := realize run
  refine ⟨bad, b, trace, sub, len, ?_, agree⟩
  cases run with
  | start => simp
  | add _ _ nd _ => exact nd

end Gaia.Inheritance
