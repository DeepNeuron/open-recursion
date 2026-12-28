import Std

namespace Coverage

-- A Boolean question is answerable exactly when it is constant on each
-- observational equivalence class. No statistical assumptions are made.
def Answers {W O : Type} (see : W → O) (q : W → Bool) : Prop :=
  ∃ decode : O → Bool, ∀ w, decode (see w) = q w

theorem criterion {W O : Type} (see : W → O) (q : W → Bool) :
    Answers see q ↔ ∀ x y, see x = see y → q x = q y := by
  constructor
  · rintro ⟨d, h⟩ x y e
    rw [← h x, ← h y, e]
  · intro h
    classical
    refine ⟨fun o => decide (∃ w, see w = o ∧ q w = true), ?_⟩
    intro w
    cases e : q w with
    | true => exact decide_eq_true ⟨w, rfl, e⟩
    | false =>
      apply decide_eq_false
      rintro ⟨v, eq, hv⟩
      have := h v w eq
      simp [e, hv] at this

abbrev Bits := List Bool
def view : Bits → Bits → Bits
  | b :: m, x :: xs => if b then x :: view m xs else view m xs
  | _, _ => []

def Recovers (m : Bits) : Prop :=
  ∀ x y : Bits, x.length = m.length → y.length = m.length →
    view m x = view m y → x.count true = y.count true → x = y

theorem allSeen (m x : Bits) (len : x.length = m.length)
    (h : m.count false = 0) : view m x = x := by
  induction m generalizing x with
  | nil => simp_all [view]
  | cons b m ih =>
    cases x with
    | nil => simp at len
    | cons a xs =>
      cases b
      · simp at h
      · simp at len h
        simp [view, ih xs len h]

theorem sufficient (m : Bits) (h : m.count false ≤ 1) : Recovers m := by
  induction m with
  | nil =>
    intro x y hx hy
    simp_all
  | cons b m ih =>
    rintro (_ | ⟨a,x⟩) (_ | ⟨c,y⟩) hx hy hv hc <;> simp at hx hy
    cases b
    · simp at h
      simp [view, allSeen m x hx h, allSeen m y hy h] at hv
      subst y
      cases a <;> cases c <;> simp_all
    · simp at h
      simp [view] at hv
      obtain ⟨rfl, e⟩ := hv
      have eq : x.count true = y.count true := by
        cases a <;> simpa using hc
      rw [ih h x y hx hy e eq]

-- With one unobserved position, both zero and one calls are possible.
theorem oneHole (m : Bits) (h : 1 ≤ m.count false) :
    ∃ x y : Bits, x.length = m.length ∧ y.length = m.length ∧
      view m x = view m y ∧ x.count true = 0 ∧ y.count true = 1 := by
  induction m with
  | nil => simp at h
  | cons b m ih =>
    cases b
    · refine ⟨false :: List.replicate m.length false, true :: List.replicate m.length false, ?_⟩
      simp [view, List.count_eq_zero]
    · rw [List.count_cons] at h
      change 1 ≤ m.count false + 0 at h
      obtain ⟨x,y,hx,hy,e,c,d⟩ := ih h
      exact ⟨false :: x, false :: y, by simp [view,hx,hy,e,c,d]⟩

-- Two hidden positions admit a swap even when the exact total is public.
theorem collision (m : Bits) (h : 2 ≤ m.count false) : ¬ Recovers m := by
  induction m with
  | nil => simp at h
  | cons b m ih =>
    intro recov
    cases b
    · rw [List.count_cons] at h
      change 2 ≤ m.count false + 1 at h
      obtain ⟨x,y,hx,hy,e,c,d⟩ := oneHole m (by omega)
      have bad := recov (true :: x) (false :: y) (by simp [hx]) (by simp [hy])
        (by simp [view,e]) (by simp [c,d])
      simp at bad
    · simp at h
      apply ih h
      intro x y hx hy e c
      have eq := recov (false :: x) (false :: y) (by simp [hx]) (by simp [hy])
        (by simp [view,e]) (by simp [c])
      exact (List.cons.inj eq).2

theorem threshold (m : Bits) : Recovers m ↔ m.count false ≤ 1 :=
  ⟨fun r => Nat.le_of_not_gt (fun h => collision m h r), sufficient m⟩

-- The public rows can include every task, label, answer and individual score.
-- They are identical by assumption. We expose even the total call count.
def intended : Bits := [true,false,false,true,false,true,true,false,true,false]
def opposite : Bits := intended.map Bool.not

theorem witness :
    intended.length = 10 ∧ intended.count true = 5 ∧ opposite.count true = 5 ∧
    (intended.zip opposite).all (fun p => p.1 != p.2) = true := by decide

def policy (a : Bool) : Bits := if a then intended else opposite

theorem noComplianceDecoder {R : Type} (rows : R) :
    ¬ Answers (fun a => (rows, (policy a).count true))
      (fun a => decide (policy a = intended)) := by
  intro decoder
  have same : (rows, (policy true).count true) = (rows, (policy false).count true) :=
    congrArg (fun n => (rows, n)) (show (policy true).count true =
      (policy false).count true by decide)
  have bad := (criterion _ _).mp decoder true false same
  revert bad
  decide

-- For this restricted two-world question, the very first audited bit suffices.
theorem firstBitSuffices :
    Answers (fun a => (policy a).head?) (fun a => decide (policy a = intended)) := by
  refine ⟨fun b => b.getD false, ?_⟩
  intro a
  cases a <;> decide

#print axioms criterion
#print axioms threshold
#print axioms witness
#print axioms noComplianceDecoder
#print axioms firstBitSuffices
end Coverage
