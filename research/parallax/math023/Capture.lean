import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Capture
open Finset
variable {I J : Type}

/-- The orbit residual counts a mask only if it hits a changed level. -/
theorem control_cost (s : Finset I) (t : Finset J) (w changed : I → ℝ)
    (hits : I → J → ℝ) (M : ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i)
    (cover : ∀ i ∈ s, changed i ≤ ∑ j ∈ t, hits i j)
    (site : ∀ j ∈ t, ∑ i ∈ s, w i*hits i j ≤ M) :
    (∑ i ∈ s, w i*changed i) ≤ (t.card:ℝ)*M := by
  calc
    _ ≤ ∑ i ∈ s, ∑ j ∈ t, w i*hits i j := by
      apply sum_le_sum
      intro i hi
      rw [← mul_sum]
      exact mul_le_mul_of_nonneg_left (cover i hi) (hw i hi)
    _ ≤ _ := by rw [sum_comm]; simpa using sum_le_sum site

/-- Variance represented by the fitted function beyond the winner signs. -/
theorem projection (s : Finset I) (p f fit base : I → ℝ)
    (orth : ∑ i ∈ s, p i*(f i-fit i)*(fit i-base i) = 0) :
    (∑ i ∈ s, p i*(f i-base i)^2) - (∑ i ∈ s, p i*(f i-fit i)^2) =
      ∑ i ∈ s, p i*(fit i-base i)^2 := by
  rw [← sum_sub_distrib]
  calc
    _ = ∑ i ∈ s, (p i*(fit i-base i)^2+2*(p i*(f i-fit i)*(fit i-base i))) :=
      sum_congr rfl fun i _ => by ring
    _ = _ := by rw [sum_add_distrib, ← mul_sum, orth]; ring

theorem cell (n u d : ℝ) (hn : 0 < n) (hu : 0 ≤ u) (cap : n*u ≤ 256*d) :
    n*u^2 ≤ (256*d)^2 * (1/n) := by
  rw [← mul_div_assoc, mul_one, le_div_iff₀ hn]
  nlinarith [mul_self_le_mul_self (mul_nonneg hn.le hu) cap]

theorem cells (s : Finset I) (n u : I → ℝ) (d : ℝ)
    (hn : ∀ i ∈ s, 0 < n i) (hu : ∀ i ∈ s, 0 ≤ u i)
    (cap : ∀ i ∈ s, n i*u i ≤ 256*d) :
    (∑ i ∈ s, n i*(u i)^2) ≤ (256*d)^2 * ∑ i ∈ s, 1/n i := by
  rw [mul_sum]
  exact sum_le_sum fun i hi => cell _ _ _ (hn i hi) (hu i hi) (cap i hi)

/-- X is the target cut width, U = X L M. -/
theorem local_budget (E G H W L n M : ℝ) (hl : 0 < L)
    (charge : W ≤ n*L*M) (orbit : L*G ≤ 2*E+2*L*W) :
    G+H ≤ 2*E/L + 2*n*L*M + H := by
  suffices G ≤ 2*E/L + 2*n*L*M by linarith
  apply le_of_mul_le_mul_left _ hl
  rw [mul_add L (2*E/L), mul_div_cancel₀ _ hl.ne']
  linarith [mul_le_mul_of_nonneg_left charge hl.le]

theorem balance (n X L M H U : ℝ) (hn : 0 < n) (hm : 0 ≤ L*M)
    (low : X ≤ n) (high : n ≤ 2*X) (scale : U = X*(L*M))
    (hist : n*H ≤ X*U) : 2*n*L*M + H ≤ 5*U := by
  have hn' : 0 ≤ X := by linarith
  have hu : 0 ≤ U := by rw [scale]; exact mul_nonneg hn' hm
  have hh : H ≤ U := le_of_mul_le_mul_left
    (hist.trans (mul_le_mul_of_nonneg_right low hu)) hn
  linarith [mul_le_mul_of_nonneg_right high hm]

theorem four_routes (E error K d m : ℝ)
    (h : E-error ≤ 2*E/4 + 1280*K*d*(2*m)) :
    E ≤ 2*error + 5120*K*d*m := by linarith

theorem song_yue (V E error eta K d m M : ℝ)
    (pos : 0 ≤ eta*V) (fit : eta*V ≤ E-2*error)
    (h : E ≤ 2*error + 5120*K*d*m) (defM : M = m^2) :
    eta^2*V^2 ≤ 5120^2*K^2*d^2*M := by
  have he : eta*V ≤ 5120*K*d*m := by linarith
  rw [defM]
  nlinarith [mul_self_le_mul_self pos he]

end Capture

#print axioms Capture.control_cost
#print axioms Capture.projection
#print axioms Capture.cell
#print axioms Capture.cells
#print axioms Capture.local_budget
#print axioms Capture.balance
#print axioms Capture.four_routes
#print axioms Capture.song_yue
