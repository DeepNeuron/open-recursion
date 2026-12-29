import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Localization
open Finset
variable {ι : Type}

/-- Aggregate the absolute first moment times the row RMS.
Quadrature weights may be absorbed into L. -/
theorem overlap (s : Finset ι) (L b : ι → ℝ) (m d u : ℝ)
    (nn : ∀ i ∈ s, 0 ≤ L i)
    (cap : ∀ i ∈ s, b i ≤ m) (hm : 0 ≤ m)
    (budget : ∑ i ∈ s, L i ≤ 2*d*u) :
    ∑ i ∈ s, L i*b i ≤ 2*d*u*m := by
  calc
    _ ≤ ∑ i ∈ s, L i*m := sum_le_sum fun i hi =>
      mul_le_mul_of_nonneg_left (cap i hi) (nn i hi)
    _ ≤ _ := by rw [← sum_mul]; exact mul_le_mul_of_nonneg_right budget hm

/-- D is the terminal energy fraction, A the energy-weighted
L1/L2 ratio, u the square root of the interval width and m the
largest permitted row RMS. -/
theorem shell (V D A d m u R : ℝ)
    (hv : 0 < V) (hD : 0 ≤ D) (hA : 0 ≤ A)
    (bound : V*(D*A) ≤ 2*d*u*m) (ratio : R*V^2 = d^2*m^2) :
    (D*A)^2 ≤ 4*u^2*R := by
  apply le_of_mul_le_mul_right _ (pow_pos hv 2)
  have h := pow_le_pow_left₀ (mul_nonneg hv.le (mul_nonneg hD hA)) bound 2
  linarith only [h, congrArg (fun x : ℝ => u^2*x) ratio]

/-- Energy below a multiple of row RMS is charged to L1 times RMS. -/
theorem below (s : Finset ι) (p x b : ι → ℝ) (z : ℝ)
    (hp : ∀ i ∈ s, 0 ≤ p i) (hx : ∀ i ∈ s, 0 ≤ x i)
    (cut : ∀ i ∈ s, x i ≤ z*b i) :
    ∑ i ∈ s, p i*x i^2 ≤ z*∑ i ∈ s, p i*x i*b i := by
  rw [mul_sum]
  refine sum_le_sum fun i hi => ?_
  have e := mul_le_mul_of_nonneg_left (cut i hi) (mul_nonneg (hp i hi) (hx i hi))
  linarith only [e]

/-- For one nonzero row, the probability of exceeding z times RMS
is at most the reciprocal of z squared. -/
theorem rare (s : Finset ι) (p x : ι → ℝ) (b z : ℝ)
    (hb : 0 < b) (hz : 0 ≤ z)
    (hp : ∀ i ∈ s, 0 ≤ p i) (cut : ∀ i ∈ s, z*b ≤ x i)
    (budget : ∑ i ∈ s, p i*x i^2 ≤ b^2) :
    z^2 * ∑ i ∈ s, p i ≤ 1 := by
  apply le_of_mul_le_mul_right _ (pow_pos hb 2)
  rw [one_mul, mul_sum, sum_mul]
  apply le_trans _ budget
  refine sum_le_sum fun i hi => ?_
  have h := mul_le_mul_of_nonneg_left
    (pow_le_pow_left₀ (mul_nonneg hz hb.le) (cut i hi) 2) (hp i hi)
  linarith only [h]

theorem half (D low z U : ℝ)
    (small : low ≤ z*U) (budget : 2*z*U ≤ D) :
    D/2 ≤ D-low := by linarith

/-- A row supported on a fraction p with constant absolute value c. -/
theorem flat_support (L B p c : ℝ) (first : L = p*c) (second : B = p*c^2) :
    L^2 = p*B := by rw [first, second]; ring

/-- The two local sign choices have identical monomial magnitudes.
The negative choice has constant squared amplitude. -/
theorem signed_block (a b c d : ℝ)
    (ha : a^2 = 1) (hb : b^2 = 1) (hc : c^2 = 1) (hd : d^2 = 1) :
    (a*c+a*d+b*c-b*d)^2 = 4 := by
  calc
    _ = a^2*(c^2+d^2+2*c*d)+b^2*(c^2+d^2-2*c*d)+2*a*b*(c^2-d^2) := by ring
    _ = _ := by rw [ha, hb, hc, hd]; ring

theorem plus_block (a b c d : ℝ) :
    a*c+a*d+b*c+b*d = (a+b)*(c+d) := by ring

/-- Extending the homogeneous product by another all-plus block
shrinks squared support by a factor of four. -/
theorem product_support (k : ℕ) :
    (1/2 : ℝ)^(2*(k+1)+1) = (1/2 : ℝ)^(2*k+1)/4 := by
  rw [show 2*(k+1)+1 = 2*k+1+2 from by omega, pow_add]
  ring

/-- L1 and L2 norms both change by at most the RMS error r. -/
theorem product_error (a b c d r : ℝ)
    (hb : 0 ≤ b) (hc : 0 ≤ c) (hcd : c ≤ d) (hr : 0 ≤ r)
    (h1 : a-c ≤ r) (h2 : b-d ≤ r) :
    a*b - c*d ≤ (b+d)*r := by
  linarith only [mul_le_mul_of_nonneg_right h1 hb,
    mul_le_mul_of_nonneg_left h2 hc, mul_le_mul_of_nonneg_right hcd hr]

/-- Sum the perturbation bound by Cauchy under unit energy normalization. -/
theorem stability (s : Finset ι) (b d r : ι → ℝ) (a : ℝ)
    (ha : 0 ≤ a)
    (h1 : ∑ i ∈ s, b i^2 ≤ 1) (h2 : ∑ i ∈ s, d i^2 ≤ 1)
    (err : ∑ i ∈ s, r i^2 ≤ a^2) :
    ∑ i ∈ s, (b i + d i)*r i ≤ 2*a := by
  have h : ∑ i ∈ s, (b i+d i)^2 ≤ 4 := by
    calc
      _ ≤ ∑ i ∈ s, (2*b i^2+2*d i^2) := sum_le_sum fun i _ => by
        linarith only [sq_nonneg (b i-d i)]
      _ ≤ _ := by rw [sum_add_distrib, ← mul_sum, ← mul_sum]; linarith
  have z := sum_mul_sq_le_sq_mul_sq s (fun i => b i + d i) r
  have t := mul_le_mul h err (sum_nonneg fun i _ => sq_nonneg (r i)) (by norm_num)
  exact le_of_sq_le_sq (z.trans (by linarith only [t])) (by linarith)

end Localization

#print axioms Localization.overlap
#print axioms Localization.shell
#print axioms Localization.below
#print axioms Localization.rare
#print axioms Localization.half
#print axioms Localization.flat_support
#print axioms Localization.signed_block
#print axioms Localization.plus_block
#print axioms Localization.product_support
#print axioms Localization.product_error
#print axioms Localization.stability
