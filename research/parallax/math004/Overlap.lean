import Conservation

namespace Overlap
open Finset
variable {B I : Type}

/-- r is the averaged row, A is block incidence. -/
theorem fractionalPeak (s : Finset B) (t : Finset I) (w P : B → ℝ)
    (A : B → I → ℝ) (r : I → ℝ) {K : ℝ}
    (hw : ∀ b ∈ s, 0 ≤ w b) (hr : ∀ i ∈ t, 0 ≤ r i)
    (price : ∀ b ∈ s, P b ≤ ∑ i ∈ t, A b i * r i)
    (capacity : ∀ i ∈ t, ∑ b ∈ s, w b * A b i ≤ 1)
    (cost : ∑ i ∈ t, r i ≤ K) : ∑ b ∈ s, w b * P b ≤ K := by
  calc
    _ ≤ ∑ b ∈ s, ∑ i ∈ t, w b * (A b i * r i) := by
      refine sum_le_sum fun b hb => ?_
      rw [← mul_sum]
      exact mul_le_mul_of_nonneg_left (price b hb) (hw b hb)
    _ = ∑ i ∈ t, (∑ b ∈ s, w b * A b i) * r i := by
      rw [sum_comm]
      simp only [sum_mul, mul_assoc]
    _ ≤ ∑ i ∈ t, r i := sum_le_sum fun i hi =>
      (mul_le_mul_of_nonneg_right (capacity i hi) (hr i hi)).trans_eq (one_mul _)
    _ ≤ K := cost

/-- v may include the inverse square root of a local penalty. -/
theorem certificate (s : Finset B) (w v P : B → ℝ) {K M : ℝ}
    (hw : ∀ b ∈ s, 0 ≤ w b) (hp : ∀ b ∈ s, 0 ≤ P b) (hm : 0 ≤ M)
    (diag : ∀ b ∈ s, v b ^ 2 ≤ M * P b ^ 2)
    (budget : ∑ b ∈ s, w b * P b ≤ K) :
    (∑ b ∈ s, w b * v b)^2 ≤ M * K^2 := by
  have nn (b : B) (hb : b ∈ s) := mul_nonneg (hw b hb) (hp b hb)
  refine (Concentration.aggregate s (fun b => w b * v b) (fun b => w b * P b)
    nn hm ?_).trans (mul_le_mul_of_nonneg_left
      (pow_le_pow_left₀ (sum_nonneg nn) budget 2) hm)
  intro b hb
  rw [mul_pow, mul_pow, mul_left_comm M]
  exact mul_le_mul_of_nonneg_left (diag b hb) (sq_nonneg _)

/-- Exact disagreement with a zero-valued outside option. -/
theorem gap (s : Finset B) (w z : B → ℝ) {h : ℝ}
    (mean : ∑ b ∈ s, w b * z b = h) :
    (∑ b ∈ s, w b * z b ^ 2) - h^2 =
    (∑ b ∈ s, w b * (z b - h)^2) + (1 - ∑ b ∈ s, w b) * h^2 := by
  have ex : ∑ b ∈ s, w b * (z b - h)^2 =
      ∑ b ∈ s, (w b * z b ^ 2 - w b * z b * (2*h) + w b * h^2) :=
    sum_congr rfl fun _ _ => by ring
  rw [ex, sum_add_distrib, sum_sub_distrib, ← sum_mul, mean, ← sum_mul]
  ring

/-- One level. w b i is the block weight on contained modes and zero
elsewhere. 'proj' is local orthogonality summed on the level for each b. -/
theorem interference (s : Finset B) (t : Finset I) (w z : B → I → ℝ)
    (a h : I → ℝ) (hw : ∀ b ∈ s, ∀ i ∈ t, 0 ≤ w b i)
    (cap : ∀ i ∈ t, ∑ b ∈ s, w b i ≤ 1)
    (mix : ∀ i ∈ t, ∑ b ∈ s, w b i * z b i = h i)
    (proj : ∀ b ∈ s, ∑ i ∈ t, w b i * z b i * a i =
      ∑ i ∈ t, w b i * z b i ^ 2) :
    (∑ i ∈ t, h i * (a i - h i)) =
      (∑ b ∈ s, ∑ i ∈ t, w b i * z b i ^ 2) - ∑ i ∈ t, h i ^ 2 ∧
    0 ≤ ∑ i ∈ t, h i * (a i - h i) := by
  have eq : ∑ i ∈ t, h i * (a i - h i) =
      (∑ b ∈ s, ∑ i ∈ t, w b i * z b i ^ 2) - ∑ i ∈ t, h i ^ 2 := by
    rw [← sum_congr (s₂ := s) rfl proj, sum_comm, ← sum_sub_distrib]
    refine sum_congr rfl fun i hi => ?_
    rw [← sum_mul, mix i hi]
    ring
  refine ⟨eq, ?_⟩
  rw [eq, sum_comm, ← sum_sub_distrib]
  refine sum_nonneg fun i hi => ?_
  rw [gap s (fun b => w b i) (fun b => z b i) (mix i hi)]
  exact add_nonneg (sum_nonneg fun b hb => mul_nonneg (hw b hb i hi) (sq_nonneg _))
    (mul_nonneg (sub_nonneg.mpr (cap i hi)) (sq_nonneg _))

theorem balance (t : Finset I) (a h : I → ℝ) :
    (∑ i ∈ t, a i ^ 2) = (∑ i ∈ t, h i ^ 2) +
      (∑ i ∈ t, (a i - h i)^2) + 2 * ∑ i ∈ t, h i * (a i - h i) := by
  rw [mul_sum, ← sum_add_distrib, ← sum_add_distrib]
  exact sum_congr rfl fun _ _ => by ring

/-- One storage channel with diagonal stiffness k. -/
theorem midpoint (x y k dt u j : ℝ) (step : y-x = dt*(u-j)) :
    k*y^2/2 - k*x^2/2 = dt*(k*(x+y)/2*u - k*(x+y)/2*j) := by
  calc
    _ = k*(x+y)/2 * (y-x) := by ring
    _ = _ := by rw [step]; ring

theorem dissipation (v m p : ℝ) :
    0 ≤ v*(3*v+m+p) + m*(v+2*m) + p*(v+2*p) := by
  nlinarith only [sq_nonneg (v+m), sq_nonneg (v+p), sq_nonneg v,
    sq_nonneg m, sq_nonneg p]

end Overlap
#print axioms Overlap.fractionalPeak
#print axioms Overlap.certificate
#print axioms Overlap.gap
#print axioms Overlap.interference
#print axioms Overlap.balance
#print axioms Overlap.midpoint
#print axioms Overlap.dissipation
