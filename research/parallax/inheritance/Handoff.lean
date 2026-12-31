import Std

namespace Inheritance

variable {T M C A : Type}

/-- A mark may collapse two origins only if all maps they share
    prescribe the same action. No requirement on disjoint maps. -/
def Sound (ok : T → C → Prop) (act : T → C → A) (mark : T → M) :=
  ∀ t u c, mark t = mark u → ok t c → ok u c → act t c = act u c

theorem interface (ok : T → C → Prop) (act : T → C → A) (mark : T → M) :
    Sound ok act mark ↔
    ∃ read : M → C → Option A,
      (∀ t c, ok t c → read (mark t) c = some (act t c)) ∧
      (∀ m c, (¬ ∃ t, mark t = m ∧ ok t c) → read m c = none) := by
  classical
  constructor
  · intro h
    refine ⟨fun m c => if e : ∃ t, mark t = m ∧ ok t c then
      some (act e.choose c) else none, ?_, ?_⟩
    · intro t c valid
      have e : ∃ u, mark u = mark t ∧ ok u c := ⟨t,rfl,valid⟩
      simp only [dif_pos e]
      exact congrArg some (h _ _ _ e.choose_spec.1 e.choose_spec.2 valid)
    · intro m c no
      exact dif_neg no
  · rintro ⟨read,h,_⟩ t u c eq a b
    apply Option.some.inj
    rw [← h t c a,← h u c b,eq]

theorem forgotten (mark : T → M) (x y : T) (ne : x ≠ y)
    (eq : mark x = mark y) (c : C) :
    ¬ ∃ recover : M → C → T, recover (mark x) c = x ∧ recover (mark y) c = y := by
  rintro ⟨r,a,b⟩
  rw [eq,b] at a
  exact ne a.symm

/-- A hidden archive can reproduce all natural observations while ignoring
    a replacement mark. A valid donor gives a separating intervention. -/
theorem bypass (mark : T → M) (read : M → C → A) (x y : T) (c : C)
    (diff : read (mark x) c ≠ read (mark y) c) :
    ∃ other : T → M → C → A,
      (∀ t d, other t (mark t) d = read (mark t) d) ∧
      (∀ t m n d, other t m d = other t n d) ∧
      other x (mark y) c ≠ read (mark y) c :=
  ⟨fun t _ d => read (mark t) d, fun _ _ => rfl, fun _ _ _ _ => rfl, diff⟩

def label (lesson a b : Bool) := if a = b then lesson else !lesson

theorem blind (a b guess : Bool) :
    (guess == label false a b).toNat + (guess == label true a b).toNat = 1 := by
  cases a <;> cases b <;> cases guess <;> decide

/-- Any distinct reservations can be separated by one fixed assay.
    Each case has its own two trays. -/
theorem detectable (x y : Bool × Bool) (d : x ≠ y) (p : Bool) :
    ∃ a b : Bool → Bool, label p (a x.1) (b x.2) ≠ label p (a y.1) (b y.2) := by
  by_cases u : x.1 = y.1
  · have v : x.2 ≠ y.2 := fun e => d (Prod.ext u e)
    refine ⟨fun _ => false, fun t => t == x.2, ?_⟩
    cases p <;> simp [label, Ne.symm v]
  · refine ⟨fun t => t == x.1, fun _ => false, ?_⟩
    cases p <;> simp [label, Ne.symm u]

/-- Even a fixed interpretation cannot be expressed by any predicate of
    a view unchanged when an unseen reading varies. -/
theorem no_early_predicate {V : Type} (view : Bool → V)
    (blindToSecond : view false = view true) (a lesson : Bool) :
    ¬ ∃ pred : V → Bool, ∀ b, pred (view b) = label lesson a b := by
  rintro ⟨pred,h⟩
  have both := congrArg pred blindToSecond
  rw [h,h] at both
  cases lesson <;> cases a <;> contradiction

/-- Without a shared convention a receiver required to handle arbitrary
    unknown, reversible mark renamings cannot distinguish conflicting actions. -/
theorem unaligned [DecidableEq M] (a b : M) (x y : A) (d : x ≠ y) :
    ¬ ∃ r : M → A, ∀ rename : M → M, (∀ m, rename (rename m) = m) →
        r (rename a) = x ∧ r (rename b) = y := by
  rintro ⟨r,h⟩
  let swap := fun m : M => if m = a then b else if m = b then a else m
  have rev (m : M) : swap (swap m) = m := by
    by_cases eq : a = b
    · subst b
      by_cases e : m = a <;> simp [swap,e]
    by_cases ea : m = a
    · subst m; simp [swap,Ne.symm eq]
    by_cases eb : m = b
    · subst m; simp [swap,Ne.symm eq]
    simp [swap,ea,eb]
  have alt := (h swap rev).1
  have old : r b = y := (h id (fun _ => rfl)).2
  simp only [swap, if_true, old] at alt
  exact d alt.symm

end Inheritance
