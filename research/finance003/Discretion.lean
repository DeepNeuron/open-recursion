/- FINANCE-003. Executable comparison and semantics on concrete, finite lists. -/
namespace Finance003

structure Mandate where
  key : Nat
  lo : Nat
  hi : Nat
  cap : Nat
  price : Nat
  deadline : Nat
  deriving Repr

structure Leg where
  key : Nat
  units : Nat
  price : Nat
  tick : Nat

def Valid (a : Mandate) : Prop :=
  0 < a.lo ∧ a.lo ≤ a.hi ∧ 0 < a.cap ∧ 0 < a.price

def Fits (a : Mandate) (x : Leg) : Prop :=
  x.key = a.key ∧ 0 < x.units ∧ 0 < x.price ∧
  x.price ≤ a.price ∧ x.tick ≤ a.deadline

def total : List Leg → Nat
  | [] => 0
  | x :: xs => x.units + total xs

def Allows (a : Mandate) (xs : List Leg) : Prop :=
  a.lo ≤ total xs ∧ total xs ≤ a.hi ∧ xs.length ≤ a.cap ∧
  ∀ x ∈ xs, Fits a x

def Refines (a b : Mandate) : Prop := ∀ xs, Allows a xs → Allows b xs

def check (a b : Mandate) : Bool :=
  decide (a.key = b.key ∧ b.lo ≤ a.lo ∧ a.hi ≤ b.hi ∧
    min a.hi a.cap ≤ b.cap ∧ a.price ≤ b.price ∧ a.deadline ≤ b.deadline)

theorem count_bound {a : Mandate} {xs : List Leg} (h : ∀ x ∈ xs, Fits a x) :
    xs.length ≤ total xs := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih =>
    have pos := (h x (by simp)).2.1
    have tail := ih (fun y hy => h y (List.mem_cons_of_mem x hy))
    simp only [List.length_cons, total]
    omega

theorem sound {a b : Mandate} (h : check a b = true) : Refines a b := by
  simp only [check, decide_eq_true_eq] at h
  obtain ⟨key, lo, hi, cap, price, deadline⟩ := h
  intro xs hx
  obtain ⟨floor, ceil, parts, fits⟩ := hx
  have bound := count_bound fits
  refine ⟨by omega, by omega, by omega, ?_⟩
  intro x mem
  obtain ⟨k, q, p, lim, t⟩ := fits x mem
  exact ⟨k.trans key, q, p, Nat.le_trans lim price, Nat.le_trans t deadline⟩

def edge (a : Mandate) (q : Nat) : Leg := ⟨a.key, q, a.price, a.deadline⟩
def low (a : Mandate) := [edge a a.lo]
def high (a : Mandate) :=
  let n := min a.hi a.cap - 1
  edge a (a.hi - n) :: List.replicate n (edge a 1)

theorem ones (a : Mandate) (n : Nat) :
    total (List.replicate n (edge a 1)) = n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [List.replicate_succ, total, ih, Nat.add_comm]
    rfl

theorem high_total (a : Mandate) : total (high a) = a.hi := by
  unfold high
  simp only [total, ones]
  simp only [edge]
  omega

theorem high_count {a : Mandate} (h : Valid a) :
    (high a).length = min a.hi a.cap := by
  unfold Valid at h
  simp only [high, List.length_cons, List.length_replicate]
  omega

theorem probes_legal {a : Mandate} (h : Valid a) :
    Allows a (low a) ∧ Allows a (high a) := by
  have len := high_count h
  obtain ⟨pos, range, parts, price⟩ := h
  constructor
  · simp [Allows, low, total, Fits, edge, pos, range, price]
    exact parts
  · rw [Allows, high_total, len]
    refine ⟨range, Nat.le_refl _, by omega, ?_⟩
    intro x mem
    simp only [high, List.mem_cons, List.mem_replicate] at mem
    rcases mem with rfl | ⟨_, rfl⟩
    · exact ⟨rfl, by simp only [edge]; omega, price, Nat.le_refl _, Nat.le_refl _⟩
    · exact ⟨rfl, Nat.zero_lt_succ 0, price, Nat.le_refl _, Nat.le_refl _⟩

theorem probes_suffice {a b : Mandate} (ha : Valid a)
    (l : Allows b (low a)) (u : Allows b (high a)) : check a b = true := by
  obtain ⟨floor, _, _, fits⟩ := l
  have f := fits (edge a a.lo) (by simp [low])
  simp only [low, total, edge, Nat.add_zero] at floor
  obtain ⟨_, ceil, parts, _⟩ := u
  rw [high_total] at ceil
  rw [high_count ha] at parts
  exact decide_eq_true ⟨f.1, floor, ceil, parts, f.2.2.2.1, f.2.2.2.2⟩

theorem exact_check {a b : Mandate} (ha : Valid a) :
    check a b = true ↔ Refines a b := by
  have h := probes_legal ha
  exact ⟨sound, fun r => probes_suffice ha (r _ h.1) (r _ h.2)⟩

theorem two_probes {a b : Mandate} (ha : Valid a) :
    Refines a b ↔ Allows b (low a) ∧ Allows b (high a) := by
  have h := probes_legal ha
  exact ⟨fun r => ⟨r _ h.1, r _ h.2⟩, fun p => sound (probes_suffice ha p.1 p.2)⟩

theorem chain {a b c : Mandate} (ha : Valid a)
    (ab : check a b = true) (bc : check b c = true) : check a c = true :=
  (exact_check ha).mpr (fun xs hx => sound bc xs (sound ab xs hx))

-- A single legal probe chosen before seeing the parent cannot certify an interval.
theorem one_probe_insufficient {a : Mandate} (ha : Valid a) (width : a.lo < a.hi)
    {xs : List Leg} (hx : Allows a xs) :
    ∃ b, Valid b ∧ Allows b xs ∧ ¬ Refines a b := by
  let b := { a with lo := total xs, hi := total xs }
  obtain ⟨floor, ceil, parts, fits⟩ := hx
  have valid : Valid b := ⟨Nat.lt_of_lt_of_le ha.1 floor, Nat.le_refl _,
    ha.2.2.1, ha.2.2.2⟩
  refine ⟨b, valid, ⟨Nat.le_refl _, Nat.le_refl _, parts, fits⟩, ?_⟩
  intro r
  have h := (exact_check ha).mpr r
  simp only [check, decide_eq_true_eq, b] at h
  omega

-- A per-leg size limit lies outside the proven family.
def demo : Mandate := ⟨0, 5, 10, 2, 1, 0⟩
def capped (xs : List Leg) : Prop :=
  Allows demo xs ∧ ∀ x ∈ xs, x.units ≤ 9

theorem per_leg_boundary :
    capped (low demo) ∧ capped (high demo) ∧
    Allows demo [edge demo 10] ∧ ¬ capped [edge demo 10] := by
  have h := probes_legal (a := demo) (by unfold Valid demo; decide)
  refine ⟨⟨h.1, ?_⟩, ⟨h.2, ?_⟩, ?_, ?_⟩
  · simp [low, demo, edge]
  · change ∀ x ∈ [edge demo 9, edge demo 1], x.units ≤ 9
    simp [edge]
  · simp [Allows, total, Fits, edge, demo]
  · intro ok
    have bad : 10 ≤ 9 := ok.2 (edge demo 10) (by simp)
    omega

end Finance003

#print axioms Finance003.exact_check
#print axioms Finance003.two_probes
#print axioms Finance003.chain
#print axioms Finance003.one_probe_insufficient
#print axioms Finance003.per_leg_boundary
