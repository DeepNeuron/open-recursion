import Moments

/-! Incidence estimate for a compressed multiplication operator. -/
namespace Coherence
open Finset
variable {X Y : Type} [Fintype X] [Fintype Y] [DecidableEq Y]

def imageSum (N : X → Finset Y) (b : Y → ℝ) (x : X) := ∑ y ∈ N x, b y

def Caps (N : X → Finset Y) (r c : ℝ) : Prop :=
  (∀ x, ((N x).card : ℝ) ≤ r) ∧
  ∀ y, ((univ.filter fun x => y ∈ N x).card : ℝ) ≤ c

lemma incidence (N : X → Finset Y) (b : Y → ℝ) {r c : ℝ}
    (hr : 0 ≤ r) (h : Caps N r c) :
    ∑ x, imageSum N b x ^ 2 ≤ (r*c) * ∑ y, b y ^ 2 := by
  calc
    _ ≤ ∑ x, r * ∑ y ∈ N x, b y ^ 2 := by
      refine sum_le_sum fun x _ => ?_
      have t := sum_mul_sq_le_sq_mul_sq (N x) (fun _ => (1:ℝ)) b
      simp only [one_mul, one_pow, sum_const, nsmul_eq_mul, mul_one] at t
      exact t.trans (mul_le_mul_of_nonneg_right (h.1 x) (sum_nonneg fun _ _ => sq_nonneg _))
    _ = r * ∑ y, ((univ.filter fun x => y ∈ N x).card : ℝ) * b y ^ 2 := by
      rw [← mul_sum]
      congr 1
      have eq (x : X) : ∑ y ∈ N x, b y ^ 2 = ∑ y, if y ∈ N x then b y ^ 2 else 0 := by
        rw [← sum_filter]
        simp
      simp_rw [eq]
      rw [sum_comm]
      refine sum_congr rfl fun y _ => ?_
      rw [← sum_filter, sum_const, nsmul_eq_mul]
    _ ≤ _ := by
      rw [mul_assoc, mul_sum _ _ c]
      exact mul_le_mul_of_nonneg_left (sum_le_sum fun y _ =>
        mul_le_mul_of_nonneg_right (h.2 y) (sq_nonneg _)) hr

/-- For degree r tests, use R = r+1. Up and down refer to the
change in size of a Walsh set under a single bit toggle. -/
theorem truncated (up down : X → Finset Y) (b : Y → ℝ) {R n a : ℝ}
    (hR : 0 ≤ R) (hn : 0 ≤ n) (hu : Caps up R n) (hd : Caps down n R)
    (scale : 4*R*n*a^2 ≤ 1) :
    ∑ x, (a * (imageSum up b x + imageSum down b x))^2 ≤ ∑ y, b y ^ 2 := by
  calc
    _ ≤ ∑ x, (2*a^2) * (imageSum up b x ^ 2 + imageSum down b x ^ 2) := by
      refine sum_le_sum fun x _ => ?_
      nlinarith only [sq_nonneg (a * (imageSum up b x - imageSum down b x))]
    _ ≤ (2*a^2) * ((R*n) * (∑ y, b y ^ 2) + (n*R) * (∑ y, b y ^ 2)) := by
      rw [← mul_sum, sum_add_distrib]
      exact mul_le_mul_of_nonneg_left
        (add_le_add (incidence up b hR hu) (incidence down b hn hd))
        (mul_nonneg zero_le_two (sq_nonneg _))
    _ = (4*R*n*a^2) * ∑ y, b y ^ 2 := by ring
    _ ≤ _ := mul_le_of_le_one_left (sum_nonneg fun _ _ => sq_nonneg _) scale

/-- With n a² = 1/(4R) the peak violates boundedness for n > 4R.
The ratio for this degree-one family is exactly 4R/n. -/
theorem flat {n a R : ℝ} (hn : 4*R < n) (hR : 0 < R)
    (eq : 4*R*n*a^2 = 1) :
    1 < (n*a)^2 ∧ n*a^2 = 4*R*(n*a^2)^2 ∧ 0 < n*a^2 := by
  have hp : 0 < n*a^2 := by
    apply pos_of_mul_pos_right _ (show 0 ≤ 4*R by linarith)
    rw [← mul_assoc, eq]
    exact zero_lt_one
  exact ⟨by nlinarith [mul_lt_mul_of_pos_right hn hp],
    by nlinarith only [congrArg (fun t => t*(n*a^2)) eq], hp⟩

end Coherence
#print axioms Coherence.truncated
#print axioms Coherence.flat
