import Std

/-! Verifying a candidate table. A test checks one deterministic row.
The global budget f permits f false Boolean answers in total. -/
namespace Cave.Audit

inductive Tree (Q : Type) where
  | done (answer : Bool)
  | ask (row : Q) (yes no : Tree Q)

variable {Q : Type}

def depth : Tree Q → Nat
  | .done _ => 0
  | .ask _ y n => max (depth y) (depth n) + 1

def ok (p : Q → Bool) (v : Bool) : Tree Q → Nat → Prop
  | .done z, _ => z = v
  | .ask i y n, f =>
    if p i then ok p v y f ∧ (0 < f → ok p v n (f-1))
    else ok p v n f ∧ (0 < f → ok p v y (f-1))

def answers (rows : List Q) (p : Q → Bool) (v : Bool) :=
  (v = true ↔ ∀ i ∈ rows, p i = true)

def solves (rows : List Q) (f : Nat) (t : Tree Q) :=
  ∀ p v, answers rows p v → ok p v t f

/-- Follow the alternative's truthful replies while the all-good
world can afford to mimic them. One extra test is unavoidable. -/
theorem pair (t : Tree Q) (p : Q → Bool) (f b : Nat)
    (one : ok (fun _ => true) true t f) (two : ok p false t b) :
    f+1 ≤ depth t := by
  induction t generalizing f with
  | done z => simp [ok] at one two; simp_all
  | ask i y n iy ino =>
    simp only [ok,if_true] at one
    rw [ok] at two
    rw [depth]
    split at two
    · have := iy f one.1 two.1
      omega
    · by_cases h : 0 < f
      · have := ino _ (one.2 h) two.1
        omega
      · omega

def work (rows : List Q) (g : Q → Nat) := (rows.map g).sum

theorem outstanding (rows : List Q) (g : Q → Nat) (h : 0 < work rows g) :
    ∃ i ∈ rows, 0 < g i := by
  induction rows with
  | nil => simp [work] at h
  | cons i is ih =>
    by_cases pos : 0 < g i
    · exact ⟨i,by simp,pos⟩
    simp only [work,List.map_cons,List.sum_cons] at h
    obtain ⟨j,m,p⟩ := ih (by unfold work; omega)
    exact ⟨j,by simp [m],p⟩

variable [DecidableEq Q]

def spend (g : Q → Nat) (i j : Q) := if j = i then g j - 1 else g j

theorem one_row (rows : List Q) (g : Q → Nat) (i : Q) (nd : rows.Nodup) :
    work rows g ≤ work rows (spend g i) + 1 := by
  induction rows with
  | nil => simp [work]
  | cons j js ih =>
    obtain ⟨absent,uniq⟩ := List.nodup_cons.mp nd
    have smaller := ih uniq
    simp only [work,List.map_cons,List.sum_cons] at *
    by_cases eq : j = i
    · subst j
      have h : js.map (spend g i) = js.map g := by
        apply List.map_congr_left
        intro k mem
        have ne : k ≠ i := by rintro rfl; exact absent mem
        simp [spend,ne]
      rw [h]
      simp [spend]
      omega
    · rw [show spend g i j = g j from if_neg eq]
      omega

def exceptRow (j i : Q) := decide (i ≠ j)

/-- g(j) is how many more yes answers at row j are required to
exclude the world in which only j fails. -/
theorem remaining (t : Tree Q) (rows : List Q) (nd : rows.Nodup)
    (g : Q → Nat) (f : Nat) (pos : 0 < work rows g)
    (clean : ok (fun _ => true) true t f)
    (alts : ∀ j ∈ rows, 0 < g j → ok (exceptRow j) false t (g j - 1)) :
    work rows g + f ≤ depth t := by
  induction t generalizing g with
  | done v =>
    obtain ⟨j,m,h⟩ := outstanding rows g pos
    have := pair (.done v) _ _ _ clean (alts j m h)
    simp [depth] at this
  | ask i y n iy _ =>
    by_cases last : work rows g = 1
    · obtain ⟨j,m,h⟩ := outstanding rows g pos
      have := pair (.ask i y n) _ _ _ clean (alts j m h)
      omega
    have less := one_row rows g i nd
    simp only [ok,if_true] at clean
    have bound := iy (spend g i) (by omega) clean.1 (by
      intro j mem h
      by_cases eq : j = i
      · subst j
        simp only [spend,if_true] at h ⊢
        have alt := alts i mem (by omega)
        rw [ok] at alt
        simp only [exceptRow,ne_eq,not_true_eq_false,decide_false,Bool.false_eq_true,if_false] at alt
        exact alt.2 (by omega)
      · simp only [spend,if_neg eq] at h ⊢
        have alt := alts j mem h
        rw [ok,if_pos (by simp [exceptRow,Ne.symm eq])] at alt
        exact alt.1)
    rw [depth]
    omega

theorem lower (rows : List Q) (nd : rows.Nodup) (nonempty : rows ≠ [])
    (f : Nat) (t : Tree Q) (h : solves rows f t) :
    rows.length*(f+1)+f ≤ depth t := by
  have cost : work rows (fun _ => f+1) = rows.length*(f+1) := by
    clear nd nonempty h
    induction rows with
    | nil => simp [work]
    | cons i is ih =>
      simp only [work,List.map_cons,List.sum_cons,List.length_cons,Nat.succ_mul] at *
      omega
  rw [← cost]
  apply remaining _ _ nd
  · rw [cost]
    exact Nat.mul_pos (by cases rows <;> simp_all) (by omega)
  · exact h _ _ (by simp [answers])
  · intro j mem _
    have no : ¬ ∀ i ∈ rows, exceptRow j i = true := by
      intro all
      simpa [exceptRow] using all j mem
    simpa using h (exceptRow j) false (by simp [answers,no])

end Cave.Audit
#print axioms Cave.Audit.lower
