import Freedom
namespace Freedom
open Key

-- Only the hidden cells are touched. Each operation is its own inverse.
def flipR (x : Cell) : Cell := (x.1,!x.2.1,x.2.2)
def flipS (x : Cell) : Cell := (x.1,x.2.1,!x.2.2)
def swap (x : Cell) : Cell := (x.1,x.2.2,x.2.1)
def couple (x : Cell) : Cell := (x.1,x.2.1 ^^ x.2.2,x.2.2)
def gated (x : Cell) : Cell := (x.1,x.2.1,x.2.2 ^^ (x.1 && x.2.1))

theorem reversible_probes (x : Cell) :
    couple (couple x) = x ∧ gated (gated x) = x ∧
    (couple x).1 = x.1 ∧ (gated x).1 = x.1 := by
  rcases x with ⟨l,r,s⟩
  cases l <;> cases r <;> cases s <;> decide

theorem invisible_iff (c : Control) :
    Compatible c c ↔ ∀ x, view (c x) = view (c (twin x)) := by
  constructor
  · exact fun h x => h _ _ ((paired _ _).mpr (.inr rfl))
  · intro h x y e
    rcases (paired x y).mp e with rfl|rfl
    · rfl
    · exact h x

theorem local_blind :
    Compatible flipR flipR ∧ Compatible flipS flipS ∧ Compatible swap swap := by
  refine ⟨?_,?_,?_⟩ <;> rw [invisible_iff] <;> rintro ⟨l,r,s⟩ <;>
    cases l <;> cases r <;> cases s <;> decide

theorem compose {c d u v : Control} (hc : Compatible c d) (hu : Compatible u v) :
    Compatible (u ∘ c) (v ∘ d) := fun x y e => hu _ _ (hc x y e)

-- Equality of all outputs up to a depth is computed by exploring a tree.
def equalTree (c : Control) (x y : Cell) : Nat → Bool
  | 0 => x.1 == y.1
  | n+1 => (x.1 == y.1) &&
    equalTree c (orbit x) (echo y) n &&
    equalTree c (turn x) (turn y) n &&
    equalTree c (c x) (c y) n &&
    equalTree c home home n

theorem tree_sound (c : Control) (x y : Cell) (n : Nat)
    (ok : equalTree c x y n = true) (w : Word) (len : w.length ≤ n) :
    (run (sys orbit c) x w).1 = (run (sys echo c) y w).1 := by
  induction n generalizing x y w with
  | zero =>
    have e : w = [] := by simpa using len
    subst w
    simpa [equalTree,run] using ok
  | succ n ih =>
    simp only [equalTree,Bool.and_eq_true,beq_iff_eq] at ok
    obtain ⟨⟨⟨⟨o,a⟩,b⟩,d⟩,r⟩ := ok
    cases w with
    | nil => exact o
    | cons k w =>
      simp only [List.length_cons,Nat.succ_le_succ_iff] at len
      cases k
      · exact ih _ _ a w len
      · exact ih _ _ b w len
      · exact ih _ _ d w len
      · exact ih _ _ r w len

set_option maxHeartbeats 1200000 in
theorem coupling_shortest :
    (∀ w : Word, w.length ≤ 4 → read (sys orbit couple) w = read (sys echo couple) w) ∧
    read (sys orbit couple) [B,A,A,C,A] = true ∧
    read (sys echo couple) [B,A,A,C,A] = false := by
  exact ⟨tree_sound couple home home 4 (by decide),rfl,rfl⟩

set_option maxHeartbeats 2000000 in
theorem six_tight :
    (∀ w : Word, w.length ≤ 5 → read (sys orbit gated) w = read (sys echo gated) w) ∧
    read (sys orbit gated) [A,B,A,A,C,A] = true ∧
    read (sys echo gated) [A,B,A,A,C,A] = false := by
  exact ⟨tree_sound gated home home 5 (by decide),rfl,rfl⟩
end Freedom
