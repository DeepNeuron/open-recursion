import Optimal

namespace Precaution
open Action

/- These hypotheses constrain what the transcript can exclude. They do
not give an event a probability, or identify a particular experience. -/
variable {Report : Type}
def Compatible (support : Report → List Nat → Prop) (r : Report) (n : Nat) :=
  support r (List.replicate n 0) ∧ support r (List.replicate n 16)

def Conditional (support : Report → List Nat → Prop) (r : Report)
    (n : Nat) (p : Plan) (b : Nat) :=
  ∀ xs : List Nat, xs.length = n → support r xs →
    total p xs ≤ p.length * xs.sum + b ∧
    ∀ a : Action, total p xs ≤ p.length * loss a xs + b

theorem unchanged {support : Report → List Nat → Prop} {r : Report}
    {n : Nat} (hn : 1 ≤ n) (h : Compatible support r n) (p : Plan) (b : Nat) :
    Conditional support r n p b ↔ Covers n p b := by
  constructor
  · intro ok
    apply (sharp n hn p b).mpr
    exact two_states n p b (ok _ (List.length_replicate ..) h.1).1
      (ok _ (List.length_replicate ..) h.2).2
  · exact fun ok xs len _ => ok xs len

theorem ambiguous {support : Report → Bool → Prop} {r : Report}
    (absent : support r false) (present : support r true) (judge : Report → Bool) :
    ∃ actual, support r actual ∧ judge r ≠ actual := by
  cases j : judge r with
  | false => exact ⟨true, present, by decide⟩
  | true => exact ⟨false, absent, by decide⟩

/-- The choice of worst case never requires assuming simultaneous harm is
likely. It does require that the high profile be in the admissible set. -/
theorem bounded_count (N : Nat) (hN : 1 ≤ N) (p : Plan) (b : Nat) :
    (∀ n, 1 ≤ n → n ≤ N → Covers n p b) ↔ Covers N p b := by
  constructor
  · exact fun all => all N hN (Nat.le_refl N)
  · intro h n hn le xs len
    have zero (k : Nat) : (List.replicate k (0 : Nat)).sum = 0 := by
      induction k with
      | zero => rfl
      | succ k ih => simp [List.replicate_succ, ih]
    have plus (l r : List Nat) : (l ++ r).sum = l.sum + r.sum := by
      induction l with
      | nil => simp
      | cons a l ih => simp [ih, Nat.add_assoc]
    have pad (f : Nat → Nat) (hzero : f 0 = 0) :
        ((xs ++ List.replicate (N - n) 0).map f).sum = (xs.map f).sum := by
      simp [List.map_replicate, hzero, plus, zero]
    have hz : clipped 0 (p.map cap) = 0 := by
      have raw := residual_raw (p.map cap) [0]
      simpa [residual] using raw
    have both := h (xs ++ List.replicate (N-n) 0) (by simp [len]; omega)
    simpa only [total, residual, loss, clipped, plus, zero, Nat.add_zero,
      pad (fun x => (List.map (fun y => min x y) (p.map cap)).sum) hz,
      pad (fun x => min _ x) (Nat.min_zero _)] using both

/-- Any positive ticket count on an uncapped loss defeats every finite
total budget. Even a single ticket leaking floor(x / d) suffices.
The state here places raw harm x in just one component. -/
theorem leakage (tickets budget d : Nat) (hd : 0 < d) :
    ∃ x : Nat, tickets * 12 + budget < x / d := by
  let k := tickets * 12 + budget
  refine ⟨(k+1)*d, ?_⟩
  rw [Nat.mul_div_cancel _ hd]
  exact Nat.lt_succ_self k

theorem no_proceed (n tickets budget : Nat) (hn : 1 ≤ n) :
    ∃ xs : List Nat, xs.length = n ∧ tickets * loss stop xs + budget < xs.sum := by
  let k := tickets * 12 + budget + 1
  have h : ∀ xs : List Nat, clipped 0 xs = 0 := by
    intro xs
    induction xs with
    | nil => rfl
    | cons a xs ih => simpa [clipped] using ih
  refine ⟨k :: List.replicate (n-1) 0, by simp; omega, ?_⟩
  rw [loss, cap, h, fee, List.sum_cons]
  unfold k
  omega

theorem unknown_count (p : Plan) (b : Nat)
    (h : ∀ n, 1 ≤ n → Covers n p b) : caps p = 0 := by
  let k := p.length * 12 + b + 2
  have hk : 1 ≤ k := by unfold k; omega
  have high := ((sharp k hk p b).mp (h k hk)).2
  rw [oracle, if_neg (by unfold k; omega)] at high
  by_cases z : caps p = 0
  · exact z
  · have ht := Nat.mul_le_mul_left k (by omega : 1 ≤ caps p)
    rw [Nat.mul_one] at ht
    unfold k at *
    omega

theorem only_stop (p : Plan) (h : caps p = 0) : ∀ a ∈ p, a = stop := by
  induction p with
  | nil => simp
  | cons a p ih =>
    change cap a + caps p = 0 at h
    have ha : cap a = 0 := by omega
    have hp := ih (by omega)
    cases a <;> simp_all [cap] <;> exact hp

#print axioms unchanged
#print axioms ambiguous
#print axioms bounded_count
#print axioms leakage
#print axioms no_proceed
#print axioms unknown_count
#print axioms only_stop
end Precaution
