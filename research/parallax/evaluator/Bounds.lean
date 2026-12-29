import Std
namespace EvaluatorAudit

abbrev Pair := Bool × Bool
abbrev Panel := List Pair

def differs (a b : Bool) := (a != b).toNat
def gap (x : Pair) := differs x.1 x.2
def edits (x y : Pair) := differs x.1 y.1 + differs x.2 y.2

def discord : Panel → Nat
  | [] => 0
  | x :: xs => gap x + discord xs

/-- Used only with equal-length panels aligned by context. -/
def distance : Panel → Panel → Nat
  | x :: xs, y :: ys => edits x y + distance xs ys
  | _, _ => 0

def Window (xs : Panel) (k d : Nat) : Prop :=
  d ≤ xs.length ∧ d ≤ discord xs + k ∧ discord xs ≤ d + k

instance (xs : Panel) (k d : Nat) : Decidable (Window xs k d) := by
  unfold Window
  infer_instance

private theorem unit_gap (p : Pair) : gap p = 0 ∨ gap p = 1 := by
  rcases p with ⟨a,b⟩
  cases a <;> cases b <;> decide

private theorem local_bound (p q : Pair) :
    gap p ≤ gap q + edits p q ∧ gap q ≤ gap p + edits p q := by
  rcases p with ⟨a,b⟩
  rcases q with ⟨c,d⟩
  cases a <;> cases b <;> cases c <;> cases d <;> decide

theorem discord_le (xs : Panel) : discord xs ≤ xs.length := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih =>
    simp only [discord,List.length_cons]
    have := unit_gap x
    omega

theorem cost_bound (xs ys : Panel) (len : ys.length = xs.length) :
    discord ys ≤ discord xs + distance xs ys ∧
    discord xs ≤ discord ys + distance xs ys := by
  induction xs generalizing ys with
  | nil =>
    have : ys = [] := by simpa using len
    subst ys
    decide
  | cons x xs ih =>
    cases ys with
    | nil => simp at len
    | cons y ys =>
      have := ih ys (by simpa using len)
      have := local_bound x y
      simp only [discord,distance]
      omega

/-- Changing a single institutional response toggles exactly one pair. -/
def toggle (x : Pair) : Pair := (x.1,!x.2)

private theorem toggle_spec (x : Pair) :
    gap (toggle x) + gap x = 1 ∧ edits x (toggle x) = 1 ∧ edits x x = 0 := by
  rcases x with ⟨a,b⟩
  cases a <;> cases b <;> decide

/-- Construct a completion for *every* integer in the proposed range.
    Each pair can be changed independently. -/
theorem realize (xs : Panel) (k d : Nat) (ok : Window xs k d) :
    ∃ ys : Panel, ys.length = xs.length ∧ distance xs ys ≤ k ∧ discord ys = d := by
  induction xs generalizing k d with
  | nil =>
    have : d = 0 := Nat.eq_zero_of_le_zero ok.1
    exact ⟨[],rfl,Nat.zero_le _,this.symm⟩
  | cons x xs ih =>
    unfold Window at ok
    simp only [List.length_cons, discord] at ok
    have hx := unit_gap x
    obtain ⟨ht,he,h0⟩ := toggle_spec x
    have hd := discord_le xs
    by_cases keep : gap x ≤ d ∧ d - gap x ≤ xs.length
    · obtain ⟨ys,l,c,v⟩ := ih k (d - gap x) (by unfold Window; omega)
      refine ⟨x :: ys, by simp [l], ?_, ?_⟩
      · simpa [distance,h0] using c
      · rw [discord,v]
        omega
    · have need : 0 < k := by omega
      obtain ⟨ys,l,c,v⟩ := ih (k-1) (d - gap (toggle x)) (by unfold Window; omega)
      refine ⟨toggle x :: ys, by simp [l], ?_, ?_⟩
      · rw [distance,he]
        omega
      · rw [discord,v]
        omega

theorem sharp (xs : Panel) (k d : Nat) :
    (∃ ys : Panel, ys.length = xs.length ∧ distance xs ys ≤ k ∧ discord ys = d)
      ↔ Window xs k d := by
  constructor
  · rintro ⟨ys,l,c,rfl⟩
    have := cost_bound xs ys l
    have := discord_le ys
    unfold Window
    omega
  · exact realize xs k d

/-- If the announced count exceeds the externally established change
    budget, at least one ordinary discordance is unavoidable. -/
theorem forced_iff (xs : Panel) (k : Nat) :
    (∀ ys : Panel, ys.length = xs.length → distance xs ys ≤ k → 0 < discord ys)
    ↔ k < discord xs := by
  constructor
  · intro h
    apply Nat.lt_of_not_ge
    intro le
    obtain ⟨ys,l,c,v⟩ := realize xs k 0 (by unfold Window; omega)
    have := h ys l c
    omega
  · intro h ys l c
    have := cost_bound xs ys l
    omega

end EvaluatorAudit

namespace EvaluatorAudit

/-- Suppose an independently attested subset of whole matched pairs is
    available from ordinary use. Order this subset first in both panels.
    Its discrepancies with the audit consume part of the same budget. -/
theorem anchored_iff (audited known free : Panel) (k total : Nat) :
    (∃ rest : Panel, known.length = audited.length ∧ rest.length = free.length ∧
      distance audited known + distance free rest ≤ k ∧
      discord known + discord rest = total) ↔
    known.length = audited.length ∧ distance audited known ≤ k ∧
    discord known ≤ total ∧
    Window free (k - distance audited known) (total - discord known) := by
  constructor
  · rintro ⟨rest,len,l,c,rfl⟩
    refine ⟨len,by omega,by omega,(sharp _ _ _).mp ⟨rest,l,by omega,?_⟩⟩
    omega
  · rintro ⟨len,c,d,w⟩
    obtain ⟨rest,l,h,v⟩ := realize _ _ _ w
    exact ⟨rest,len,l,by omega,by omega⟩

/-- No budget stronger than the panel size means all discrepancy counts
    are possible, even for a perfectly invariant announced evaluator. -/
theorem uninformative (xs : Panel) (k d : Nat) (large : xs.length ≤ k)
    (bounded : d ≤ xs.length) :
    ∃ ys : Panel, ys.length = xs.length ∧ distance xs ys ≤ k ∧ discord ys = d := by
  have := discord_le xs
  apply realize
  unfold Window
  omega

end EvaluatorAudit

#print axioms EvaluatorAudit.discord_le
#print axioms EvaluatorAudit.cost_bound
#print axioms EvaluatorAudit.realize
#print axioms EvaluatorAudit.sharp
#print axioms EvaluatorAudit.forced_iff
#print axioms EvaluatorAudit.anchored_iff
#print axioms EvaluatorAudit.uninformative
