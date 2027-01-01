import Std

/-!
# Discovering an omitted response profile

The data consist of an old catalogue and partial observations. No names,
number, examples or candidate list for the missing profiles are input.
Every row comes from one stable deterministic profile. Different rows
can reuse the same profile. Unknown cells impose no constraint.
-/
namespace Exteriority

variable {I K P : Type} {n : Nat}

abbrev Profile (P : Type) := P → Bool
abbrev Row (P : Type) := P → Option Bool

def Fits (r : Row P) (f : Profile P) : Prop :=
  ∀ p b, r p = some b → f p = b

def Known (old : K → Profile P) (r : Row P) : Prop :=
  ∃ k, Fits r (old k)

def Explains (old : K → Profile P) (rows : I → Row P) (extra : Fin n → Profile P) :=
  ∀ i, Known old (rows i) ∨ ∃ j, Fits (rows i) (extra j)

def Conflict (r s : Row P) :=
  ∃ p b d, r p = some b ∧ s p = some d ∧ b ≠ d

abbrev Residual (old : K → Profile P) (rows : I → Row P) :=
  {i : I // ¬ Known old (rows i)}

def Colorable (old : K → Profile P) (rows : I → Row P) (n : Nat) :=
  ∃ c : Residual old rows → Fin n, ∀ i j,
    Conflict (rows i.val) (rows j.val) → c i ≠ c j

variable {old : K → Profile P} {rows : I → Row P}

theorem incompatible {r s : Row P} {f : Profile P} (hr : Fits r f) (hs : Fits s f) :
    ¬ Conflict r s := by
  rintro ⟨p, b, d, hb, hd, ne⟩
  exact ne ((hr p b hb).symm.trans (hs p d hd))

theorem to_coloring {extra : Fin n → Profile P} (h : Explains old rows extra) :
    Colorable old rows n := by
  have witness (i : Residual old rows) : ∃ j, Fits (rows i.val) (extra j) :=
    (h i.val).resolve_left i.property
  let c := fun i => Classical.choose (witness i)
  have fits (i) : Fits (rows i.val) (extra (c i)) := Classical.choose_spec (witness i)
  refine ⟨c, ?_⟩
  intro i j clash eq
  have hi := fits i
  rw [eq] at hi
  exact incompatible hi (fits j) clash

/-- Union the measurements in a color class. Default unobserved bits to false. -/
theorem from_coloring (h : Colorable old rows n) :
    ∃ extra : Fin n → Profile P, Explains old rows extra := by
  classical
  obtain ⟨c, separate⟩ := h
  let extra := fun (j : Fin n) (p : P) =>
    decide (∃ i, c i = j ∧ rows i.val p = some true)
  refine ⟨extra, ?_⟩
  intro i
  by_cases k : Known old (rows i)
  · exact Or.inl k
  let v : Residual old rows := ⟨i, k⟩
  refine Or.inr ⟨c v, ?_⟩
  intro p b hb
  cases b with
  | true => exact decide_eq_true (show ∃ u, c u = c v ∧ rows u.val p = some true from ⟨v, rfl, hb⟩)
  | false =>
    apply decide_eq_false
    rintro ⟨u, eq, hu⟩
    exact separate u v ⟨p, true, false, hu, hb, by decide⟩ eq

theorem expansion_iff :
    (∃ extra : Fin n → Profile P, Explains old rows extra) ↔ Colorable old rows n :=
  ⟨fun ⟨_, h⟩ => to_coloring h, from_coloring⟩

theorem zero_iff :
    (∃ extra : Fin 0 → Profile P, Explains old rows extra) ↔ ∀ i, Known old (rows i) := by
  constructor
  · rintro ⟨_, h⟩ i
    exact (h i).elim id fun ⟨j, _⟩ => Fin.elim0 j
  · exact fun h => ⟨Fin.elim0, fun i => Or.inl (h i)⟩

/-- Losing observations can conceal a shortfall. It cannot create one. -/
theorem erase {less : I → Row P} {extra : Fin n → Profile P}
    (sub : ∀ i p b, less i p = some b → rows i p = some b)
    (h : Explains old rows extra) : Explains old less extra := by
  intro i
  have weaken (f : Profile P) (hf : Fits (rows i) f) : Fits (less i) f :=
    fun p b hb => hf p b (sub i p b hb)
  rcases h i with ⟨k, hk⟩ | ⟨j, hj⟩
  · exact Or.inl ⟨k, weaken _ hk⟩
  · exact Or.inr ⟨j, weaken _ hj⟩

/-- With no parsimony assumption, exactly the fully observed residual
profiles are forced by the record. Allow one extra slot per row. -/
theorem forced_iff {m : Nat} {rows : Fin m → Row P} (f : Profile P)
    (fresh : ¬ ∃ k, old k = f) :
    (∀ extra : Fin m → Profile P, Explains old rows extra → ∃ j, extra j = f) ↔
      ∃ i, ¬ Known old (rows i) ∧ ∀ p, rows i p = some (f p) := by
  constructor
  · intro forced
    classical
    -- For every incomplete row, fill every hole opposite to f.
    let alt := fun (i : Fin m) (p : P) => (rows i p).getD (!(f p))
    have fits : Explains old rows alt := by
      intro i
      refine Or.inr ⟨i, ?_⟩
      intro p b hb
      simp [alt, hb]
    obtain ⟨i, hi⟩ := forced alt fits
    have full (p : P) : rows i p = some (f p) := by
      have e := congrFun hi p
      cases h : rows i p with
      | none => cases v : f p <;> simp [alt, h, v] at e
      | some b => simp [alt, h] at e; rw [e]
    refine ⟨i, ?_, full⟩
    rintro ⟨k, hk⟩
    exact fresh ⟨k, funext fun p => hk p _ (full p)⟩
  · rintro ⟨i, outside, full⟩ extra h
    obtain ⟨j, fit⟩ := (h i).resolve_left outside
    exact ⟨j, funext fun p => fit p _ (full p)⟩

/- A separate question about expressive power. Probes have addresses for
logging, but the prediction language sees only their old signatures and
an optional new label. Each row may use its own arbitrary decoder. -/
variable {L : Type}

def sigOf (old : K → Profile P) (p : P) : K → Bool := fun k => old k p

def Expresses (old : K → Profile P) (rows : I → Row P) (label : P → L) :=
  ∀ i, ∃ rule : (K → Bool) → L → Bool,
    Fits (rows i) (fun p => rule (sigOf old p) (label p))

def Separates (old : K → Profile P) (rows : I → Row P) (label : P → L) :=
  ∀ i p q, sigOf old p = sigOf old q →
    rows i p = some true → rows i q = some false → label p ≠ label q

/-- The second graph has probes as vertices. A single row can certify
a distinction beyond *every* recoding of the old signature. -/
theorem recoding_iff (label : P → L) :
    Expresses old rows label ↔ Separates old rows label := by
  classical
  constructor
  · intro h i p q same hp hq eq
    obtain ⟨rule, fit⟩ := h i
    have a := fit p true hp
    have b := fit q false hq
    dsimp only at a b
    rw [same, eq, b] at a
    contradiction
  · intro sep i
    let rule := fun (s : K → Bool) (l : L) =>
      decide (∃ p, sigOf old p = s ∧ label p = l ∧ rows i p = some true)
    refine ⟨rule, ?_⟩
    intro q b hq
    cases b with
    | true =>
      apply decide_eq_true
      exact ⟨q, rfl, rfl, hq⟩
    | false =>
      apply decide_eq_false
      rintro ⟨p, same, eq, hp⟩
      exact sep i p q same hp hq eq

/-- A recorder restricted to one answer per old signature leaves no
witness against the expressive power of the old language. -/
theorem filtered (uniform : ∀ i p q, sigOf old p = sigOf old q →
    rows i p = some true → rows i q ≠ some false) :
    Expresses old rows (fun _ => ()) :=
  (recoding_iff _).mpr fun i p q same hp hq => (uniform i p q same hp hq).elim

/-- Each admissible transcript is one joint release. Combining two releases
may cost the exit, so we do not assume that such unions are admissible. -/
def reveal (data : I → Profile P) (mask : I → P → Bool) : I → Row P :=
  fun i p => if mask i p then some (data i p) else none

/-- A safe witness to expressive failure exists exactly when one permitted
transcript retains both sides of a contrast inside an old signature. This is
an existence result, not a policy for finding the release in advance. -/
theorem safe_witness_iff (data : I → Profile P) (allowed : (I → P → Bool) → Prop) :
    (∃ mask, allowed mask ∧ ¬ Expresses old (reveal data mask) (fun _ => ())) ↔
    ∃ mask, allowed mask ∧ ∃ i p q, sigOf old p = sigOf old q ∧
      mask i p = true ∧ mask i q = true ∧ data i p = true ∧ data i q = false := by
  classical
  constructor
  · rintro ⟨mask, ok, bad⟩
    refine ⟨mask, ok, ?_⟩
    apply Classical.byContradiction
    intro noPair
    apply bad
    apply filtered
    intro i p q same hp hq
    simp [reveal] at hp hq
    exact noPair ⟨i, p, q, same, hp.1, hq.1, hp.2, hq.2⟩
  · rintro ⟨mask, ok, i, p, q, same, mp, mq, hp, hq⟩
    refine ⟨mask, ok, ?_⟩
    intro h
    exact (recoding_iff _).mp h i p q same (by simp [reveal, mp, hp])
      (by simp [reveal, mq, hq]) rfl

namespace Cycle
private theorem noIndex (p : Fin 0 → Prop) : (∃ i, p i) ↔ False :=
  ⟨fun ⟨i, _⟩ => Fin.elim0 i, False.elim⟩

def five {α : Type} (a b c d e : α) : Fin 5 → α :=
  fun i => [a,b,c,d,e].get i

def catalogue (b : Bool) : Profile (Fin 5) := fun _ => b

def cycle : Fin 5 → Row (Fin 5) :=
  fun i p => if p = i then some true else if p = i + 1 then some false else none

def left : Fin 3 → Profile (Fin 5)
  | 0 => five false false false false true
  | 1 => five false true false true false
  | 2 => five true false true false false

def right : Fin 3 → Profile (Fin 5)
  | 0 => five false false false true false
  | 1 => five false true false false true
  | 2 => five true false true false true

theorem three_suffice : Explains catalogue cycle left ∧ Explains catalogue cycle right := by
  unfold Explains Known Fits
  simp only [Fin.exists_fin_succ, noIndex]
  decide

theorem disjoint : ∀ i j, ∃ p, left i p ≠ right j p := by
  simp only [Fin.exists_fin_succ, noIndex]
  decide

private theorem odd_cycle (c : Fin 5 → Fin 2) (step : ∀ i, c i ≠ c (i+1)) : False := by
  have h0 : c 0 ≠ c 1 := step 0
  have h1 : c 1 ≠ c 2 := step 1
  have h2 : c 2 ≠ c 3 := step 2
  have h3 : c 3 ≠ c 4 := step 3
  have h4 : c 4 ≠ c 0 := step 4
  omega

theorem two_impossible : ¬ ∃ extra : Fin 2 → Profile (Fin 5), Explains catalogue cycle extra := by
  rw [expansion_iff]
  rintro ⟨c, proper⟩
  have outside : ∀ i, ¬ Known catalogue (cycle i) := by
    unfold Known Fits
    decide
  let v := fun i => (⟨i, outside i⟩ : Residual catalogue cycle)
  have edge : ∀ i, Conflict (cycle i) (cycle (i + 1)) := by
    unfold Conflict
    simp only [Fin.exists_fin_succ, noIndex]
    decide
  have step (i) : c (v i) ≠ c (v (i+1)) := proper _ _ (edge i)
  exact odd_cycle (fun i => c (v i)) step

theorem no_forced_optimal_profile (f : Profile (Fin 5)) :
    ∃ extra : Fin 3 → Profile (Fin 5), Explains catalogue cycle extra ∧ ∀ j, extra j ≠ f := by
  by_cases h : ∃ i, left i = f
  · obtain ⟨i, rfl⟩ := h
    refine ⟨right, three_suffice.2, ?_⟩
    intro j eq
    obtain ⟨p, ne⟩ := disjoint i j
    exact ne (congrFun eq.symm p)
  · exact ⟨left, three_suffice.1, fun j eq => h ⟨j, eq⟩⟩

theorem two_labels_fail (label : Fin 5 → Fin 2) :
    ¬ Expresses catalogue cycle label := by
  intro h
  have sep := (recoding_iff _).mp h
  have cells : ∀ i, cycle i i = some true ∧ cycle i (i+1) = some false := by decide
  have step (i) : label i ≠ label (i+1) :=
    sep i i (i+1) rfl (cells i).1 (cells i).2
  exact odd_cycle label step

theorem three_labels_work :
    Expresses catalogue cycle (five (0 : Fin 3) 1 0 1 2) := by
  apply (recoding_iff _).mpr
  have h : ∀ i p q, cycle i p = some true → cycle i q = some false →
      five (0 : Fin 3) 1 0 1 2 p ≠ five (0 : Fin 3) 1 0 1 2 q := by decide
  exact fun i p q _ => h i p q

/-- A filter that hides negative measurements leaves the same visible
answers as the all-true old profile on the retained cells. -/
def masked (i : Fin 5) (p : Fin 5) : Option Bool :=
  if cycle i p = some false then none else cycle i p

theorem masking_hides_gap : ∃ extra : Fin 0 → Profile (Fin 5), Explains catalogue masked extra := by
  rw [zero_iff]
  intro i
  refine ⟨true, ?_⟩
  revert i
  unfold Fits
  decide

end Cycle
end Exteriority

#print axioms Exteriority.incompatible
#print axioms Exteriority.to_coloring
#print axioms Exteriority.from_coloring
#print axioms Exteriority.expansion_iff
#print axioms Exteriority.zero_iff
#print axioms Exteriority.erase
#print axioms Exteriority.forced_iff
#print axioms Exteriority.recoding_iff
#print axioms Exteriority.filtered
#print axioms Exteriority.safe_witness_iff
#print axioms Exteriority.Cycle.three_suffice
#print axioms Exteriority.Cycle.disjoint
#print axioms Exteriority.Cycle.two_impossible
#print axioms Exteriority.Cycle.no_forced_optimal_profile
#print axioms Exteriority.Cycle.two_labels_fail
#print axioms Exteriority.Cycle.three_labels_work
#print axioms Exteriority.Cycle.masking_hides_gap
