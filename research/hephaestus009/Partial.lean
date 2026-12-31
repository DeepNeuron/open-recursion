import Std

/- Masses are nonnegative integers on a common scale.
   For a binary channel, a and b are the masses of 0→1 and 1→0.
   A fresh draw adds u to column 0 and v to column 1 in both rows. -/
namespace Partial

theorem identify (a b u v q : Nat) (ha : a = v) (hb : b = u)
    (hq : u + v = q) : a + b = q := by omega

-- A common submeasure cannot exceed the off-diagonal masses.
theorem maximal (n a b : Nat) (h : a + b ≤ n) :
    (∀ u v : Nat, u ≤ n-a → u ≤ b → v ≤ a → v ≤ n-b → u+v ≤ a+b) ∧
    (b ≤ n-a ∧ a ≤ n-b ∧ b+a = a+b) := by
  constructor
  · intro u v hu hb hv hn
    omega
  · omega

-- Centered prediction gap after one step is the replay fraction.
theorem gap (n a b : Nat) (h : a+b ≤ n) : (n-b) - a + (a+b) = n := by
  omega

-- A randomized write has masses ws. Against an arbitrary fresh point
-- mass, even perfect detection of every mismatch misses at least the
-- largest write mass in the worst case.
theorem heavy (ws : List Nat) (h : ws ≠ []) :
    ∃ w ∈ ws, ws.sum ≤ ws.length * w := by
  induction ws with
  | nil => contradiction
  | cons x xs ih =>
    by_cases e : xs = []
    · subst xs
      exact ⟨x, by simp, by simp⟩
    obtain ⟨w, hw, bound⟩ := ih e
    simp only [List.sum_cons, List.length_cons, Nat.succ_mul]
    by_cases l : x ≤ w
    · exact ⟨w, List.mem_cons_of_mem _ hw, by omega⟩
    · have := Nat.mul_le_mul_left xs.length (Nat.le_of_not_ge l)
      exact ⟨x, List.mem_cons_self, by omega⟩

theorem worst (ws : List Nat) (h : ws ≠ []) :
    ∃ w ∈ ws, ∀ alarms : Nat, alarms + w ≤ ws.sum →
      ws.length * alarms + ws.sum ≤ ws.length * ws.sum := by
  obtain ⟨w, mem, big⟩ := heavy ws h
  refine ⟨w, mem, ?_⟩
  intro alarms ha
  have hm := Nat.mul_le_mul_left ws.length ha
  rw [Nat.mul_add] at hm
  omega

-- For uniform writes exactly d-1 out of d inputs differ for each
-- possible fresh output. Sum those disjoint mismatch masses.
theorem uniform (d : Nat) (fresh : List Nat) :
    (fresh.map (fun m => (d-1)*m)).sum = (d-1)*fresh.sum := by
  induction fresh with
  | nil => simp
  | cons x xs ih =>
    simp only [List.map_cons, List.sum_cons, ih, Nat.mul_add]

-- Model I chooses either the constant function y or identity.
-- Model II erases one randomly selected half of the input alphabet.
def response (y : Fin 8) (half : Bool) (c : Fin 8) :=
  if decide (c.val < 4) == half then y else c

theorem twin (y c : Fin 8) :
    (response y false c = c ∧ response y true c = y) ∨
    (response y false c = y ∧ response y true c = c) := by
  unfold response
  cases decide (c.val < 4) <;> simp

theorem retains (y : Fin 8) (half : Bool) :
    ∃ i j, response y half i ≠ response y half j := by
  cases half
  · exact ⟨0, 1, by simp [response]⟩
  · exact ⟨4, 5, by change (4 : Fin 8) ≠ 5; decide⟩

-- Given a conditional unsafe-pass bound A/B on the good calibration
-- event, add the two disjoint risk contributions (in common units).
theorem transfer (bad good total : Nat)
    (diag : 100*bad ≤ total) (test : 25*good ≤ total) :
    20*(bad+good) ≤ total := by omega

set_option exponentiation.threshold 4096 in
theorem boundary :
    25 * 249583^1929 ≤ 250000^1929 ∧
    250000^1928 < 25 * 249583^1928 ∧
    22 * 500^748 < 100 * 499^748 := by decide

end Partial

#print axioms Partial.identify
#print axioms Partial.maximal
#print axioms Partial.gap
#print axioms Partial.heavy
#print axioms Partial.worst
#print axioms Partial.uniform
#print axioms Partial.twin
#print axioms Partial.retains
#print axioms Partial.transfer
#print axioms Partial.boundary
