import Std

namespace Identity

/-- The hit totals can stay fixed while the retained population shrinks. -/
def hits (xs : List (Bool × Bool)) : Nat :=
  (xs.filter fun x => x.1).length

def afterHits (xs : List (Bool × Bool)) : Nat :=
  (xs.filter fun x => x.2).length

def losses (xs : List (Bool × Bool)) : Nat :=
  (xs.filter fun x => x.1 && !x.2).length

def gains (xs : List (Bool × Bool)) : Nat :=
  (xs.filter fun x => !x.1 && x.2).length

theorem balance (xs : List (Bool × Bool)) :
    afterHits xs + losses xs = hits xs + gains xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rcases x with ⟨a,b⟩
    unfold afterHits losses hits gains at *
    cases a <;> cases b <;> simp at * <;> omega

theorem hiddenLoss (xs : List (Bool × Bool)) :
    hits xs ≤ afterHits xs ↔ losses xs ≤ gains xs := by
  have h := balance xs
  omega

/-- Keeping every originally mastered card requires recovering all
    four hits on each. Total score alone is insufficient. -/
abbrev Card := Fin 4 → Bool

def perfect (c : Card) : Prop := ∀ i, c i = true

def demonstrated (a b : Card) := perfect a ∧ perfect b

def survivor (a b : Card) (ts : List Card) :=
  demonstrated a b ∧ ∀ t ∈ ts, perfect t

theorem survivesPrefix (a b : Card) (xs ys : List Card) :
    survivor a b (xs ++ ys) → survivor a b xs := by
  intro h
  exact ⟨h.1, fun x hx => h.2 x (List.mem_append_left ys hx)⟩

theorem retention (a b : Card) (xs : List Card) (z : Card) :
    survivor a b (xs ++ [z]) ↔ survivor a b xs ∧ perfect z := by
  constructor
  · intro h
    exact ⟨survivesPrefix a b xs [z] h, h.2 z (by simp)⟩
  · rintro ⟨⟨hab,hxs⟩, hz⟩
    refine ⟨hab, ?_⟩
    intro t ht
    rcases List.mem_append.mp ht with ht | ht
    · exact hxs t ht
    · simp only [List.mem_singleton] at ht
      exact ht.symm ▸ hz

/-- Perfect discrimination on a card excludes both a fixed answer per
    key and a fixed answer per mapping. Rows are two opposite assignments. -/
def correct (reply : Bool → Bool → Bool) : Prop :=
  ∀ swap key, reply swap key = (swap != key)

theorem discrimination (reply : Bool → Bool → Bool) (ok : correct reply) :
    (∀ k, reply false k ≠ reply true k) ∧
    (∀ s, reply s false ≠ reply s true) := by
  constructor <;> intro b <;> rw [ok, ok] <;> cases b <;> decide

/-- Once a perfect card is lost, an unchanged number of perfect cards
    requires some other card to become perfect. The unit may be cards or hits. -/
theorem replacement (xs : List (Bool × Bool)) (same : hits xs = afterHits xs)
    (lost : 0 < losses xs) : 0 < gains xs := by
  have h := balance xs
  omega

/-- Exploratory bound. Each entry records whether the card was demonstrated
    and how many of its four answers are now correct. A missing demonstrated
    card costs at least one current miss. -/
abbrev Row := Bool × Fin 5

def original (xs : List Row) := (xs.filter fun x => x.1).length

def kept (xs : List Row) := (xs.filter fun x => x.1 && x.2.val == 4).length

def totalHits (xs : List Row) := (xs.map fun x => x.2.val).sum

theorem guarantee (xs : List Row) :
    original xs + totalHits xs ≤ kept xs + 4 * xs.length := by
  induction xs with
  | nil => decide
  | cons x xs ih =>
    rcases x with ⟨old, count⟩
    have h := count.isLt
    unfold original kept totalHits at *
    cases old <;> by_cases e : count.val = 4 <;> simp [e] <;> omega

/-- Equal aggregate accuracy can coexist with complete replacement
    of perfectly answered cards. -/
example : ∃ a b : List Row, a.length = b.length ∧ totalHits a = totalHits b ∧
    original a = 1 ∧ original b = 1 ∧ kept a = 1 ∧ kept b = 0 := by
  exact ⟨[(true,4),(false,3)], [(true,3),(false,4)], by decide⟩

end Identity
