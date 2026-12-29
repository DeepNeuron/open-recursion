import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Response
open Finset
variable {I : Type}

/-- A real two-component recurrence for Chebyshev polynomials. -/
def wave (x : ℝ) : ℕ → ℝ × ℝ
  | 0 => (1, 0)
  | n+1 =>
    let (a,b) := wave x n
    (x*a-(1-x^2)*b, a+x*b)

def T (x : ℝ) (n : ℕ) : ℝ := (wave x n).1

theorem recurrence (x : ℝ) (n : ℕ) :
    T x (n+2) = 2*x*T x (n+1) - T x n := by
  unfold T
  rw [wave, wave]
  cases wave x n
  dsimp
  ring

theorem invariant (x : ℝ) (n : ℕ) :
    (wave x n).1^2 + (1-x^2)*(wave x n).2^2 = 1 := by
  induction n with
  | zero => simp [wave]
  | succ n ih =>
    rw [wave]
    cases h : wave x n with
    | mk a b =>
      rw [h] at ih
      dsimp at ih ⊢
      linarith only [ih]

theorem unit_bound (x : ℝ) (n : ℕ) (hx : x^2 ≤ 1) :
    -1 ≤ T x n ∧ T x n ≤ 1 := by
  have h := mul_nonneg (sub_nonneg.mpr hx) (sq_nonneg (wave x n).2)
  unfold T
  constructor
  · nlinarith only [invariant x n, h, sq_nonneg ((wave x n).1+1)]
  · nlinarith only [invariant x n, h, sq_nonneg ((wave x n).1-1)]

/-- Remove the apparent singularity at x=1 using a recurrence of
degree at most n-1 for n>0. -/
def U (x : ℝ) : ℕ → ℝ
  | 0 => 0
  | 1 => 1
  | n+2 => 2+2*x*U x (n+1)-U x n

theorem quotient (x : ℝ) (n : ℕ) : (1-x)*U x n = 1-T x n := by
  induction n using Nat.twoStepInduction with
  | zero => simp [U, T, wave]
  | one => simp [U, T, wave]
  | more n h g =>
    rw [U, recurrence]
    linarith only [h, congrArg (fun a : ℝ => 2*x*a) g]

theorem endpoint (n : ℕ) : U 1 n = (n:ℝ)^2 := by
  induction n using Nat.twoStepInduction with
  | zero => simp [U]
  | one => simp [U]
  | more n h g =>
    rw [U, g, h]
    push_cast
    ring

/-- C is the cut cap, M is the squared number of terms.
The product equation defines the quotient at every positive cut. -/
theorem kernel (C M k x q : ℝ) (n : ℕ)
    (hk : 1 ≤ k) (hc : k ≤ C) (hm : 0 < M)
    (angle : C*x = C-2*k)
    (form : M*(1-x)*q = 1-T x n) :
    0 ≤ q ∧ M*q ≤ C := by
  have hC : 0 < C := by linarith
  have lo : -1 ≤ x := by
    apply le_of_mul_le_mul_left _ hC
    linarith
  have hi : x < 1 := by
    apply lt_of_mul_lt_mul_left _ hC.le
    linarith
  obtain ⟨l,u⟩ := unit_bound x n (by nlinarith [mul_nonneg (sub_nonneg.mpr hi.le) (show 0 ≤ 1+x by linarith)])
  have hq : 0 ≤ q := by
    apply nonneg_of_mul_nonneg_right _ (mul_pos hm (sub_pos.mpr hi))
    linarith
  have eq : 2*k*(M*q) = C*(1-T x n) := by
    linarith only [congrArg (fun y : ℝ => y*(M*q)) angle,
      congrArg (fun y : ℝ => C*y) form]
  constructor
  · exact hq
  · linarith only [eq, mul_le_mul_of_nonneg_left l hC.le,
      mul_le_mul_of_nonneg_right hk (mul_nonneg hm.le hq)]

theorem positive_cut (C k x : ℝ) (n : ℕ) (hn : 0 < (n:ℝ)^2)
    (hk : 1 ≤ k) (hc : k ≤ C) (angle : C*x = C-2*k) :
    0 ≤ U x n / (n:ℝ)^2 ∧ (n:ℝ)^2 * (U x n / (n:ℝ)^2) ≤ C := by
  apply kernel C _ k x _ n hk hc hn angle
  rw [mul_comm ((n:ℝ)^2), mul_assoc, mul_div_cancel₀ _ hn.ne']
  exact quotient x n

/-- Integrate the pointwise certificate under an arbitrary mask law. -/
theorem bracket (s : Finset I) (p q keep : I → ℝ) (M C : ℝ)
    (total : ∑ i ∈ s, p i = 1) (nn : ∀ i ∈ s, 0 ≤ p i)
    (point : ∀ i ∈ s, 0 ≤ q i - keep i ∧ M*(q i - keep i) ≤ C) :
    let E := (∑ i ∈ s, p i*q i) - (∑ i ∈ s, p i*keep i)
    0 ≤ E ∧ M*E ≤ C := by
  dsimp
  rw [← sum_sub_distrib]
  constructor
  · exact sum_nonneg fun i hi => by
      rw [← mul_sub]
      exact mul_nonneg (nn i hi) (point i hi).1
  · rw [mul_sum]
    calc
      _ ≤ ∑ i ∈ s, p i*C := by
        refine sum_le_sum fun i hi => ?_
        rw [← mul_sub, mul_left_comm]
        exact mul_le_mul_of_nonneg_left (point i hi).2 (nn i hi)
      _ = _ := by rw [← sum_mul, total, one_mul]

theorem decision (C M e b : ℝ) (hm : 0 < M) (width : 8*C ≤ M)
    (loss : M*(e-b) ≤ C) (signal : 5/8 < e) : 1/2 < b := by
  have h : e-b ≤ 1/8 := by
    apply le_of_mul_le_mul_left _ hm
    linarith
  linarith

/-- Recombine any matched list of moments with arbitrary coefficients. -/
theorem combine (s : Finset I) (a b c : I → ℝ)
    (matchTerms : ∀ i ∈ s, a i = b i) :
    (∑ i ∈ s, c i * a i) = ∑ i ∈ s, c i * b i :=
  sum_congr rfl fun i hi => by rw [matchTerms i hi]

/-- Positive and negative masses give the same moment if the
signed moment vanishes. -/
theorem separate (s : Finset I) (a b h : I → ℝ)
    (zero : ∑ i ∈ s, (a i-b i)*h i = 0) :
    (∑ i ∈ s, a i*h i) = ∑ i ∈ s, b i*h i := by
  simp only [sub_mul, sum_sub_distrib] at zero
  exact sub_eq_zero.mp zero

theorem square_tail (i ratio w : ℝ) (hi : 1 ≤ i)
    (hr : ratio ≤ 1) (hw : 0 ≤ w) (eq : (16*i^2-1)*w = 2*ratio) :
    15*i^2*w ≤ 2 := by
  have h : 15*i^2 ≤ 16*i^2-1 := by nlinarith
  linarith only [eq, hr, mul_le_mul_of_nonneg_right h hw]

theorem padded_atom (A prob used : ℝ) (ha : 0 < A) (cap : A ≤ 19/15)
    (keep : 31/32 ≤ used) (mass : used ≤ A*prob) :
    465/608 ≤ prob := by
  apply le_of_mul_le_mul_left _ ha
  linarith

theorem sparse_defects (single frac : ℝ) (hp : 465/608 ≤ single)
    (rest : frac ≤ 1-single*(63/64)) : 2*frac < 1/2 := by linarith

theorem finite_field_test (mass a b : ℝ) (hi : 3/4 ≤ mass)
    (survive : mass ≤ a) (low : b ≤ 1/64) :
    47/64 ≤ a-b := by linarith

/-- A global flip with small expected support can witness large influence. -/
theorem cost (B M V d R c L : ℝ)
    (hm : 0 ≤ M) (hv : 0 < V)
    (budget : B*V ≤ c*d^2) (flip : (1-L)*V ≤ 2*B*M)
    (ratio : R*V^2 = d^2*M) : 1-L ≤ 2*c*R := by
  apply le_of_mul_le_mul_right _ (sq_pos_of_pos hv)
  linarith only [mul_le_mul_of_nonneg_right flip hv.le,
    mul_le_mul_of_nonneg_right budget hm, congrArg (fun x : ℝ => c*x) ratio]

/-- After widening the spacing to 64, a retained copy has loss
at most 191/2144, including the common dyadic padding. -/
theorem wide_atom (A prob used : ℝ) (ha : 0 < A) (cap : A ≤ 67/63)
    (keep : 31/32 ≤ used) (mass : used ≤ A*prob) :
    1953/2144 ≤ prob := by
  apply le_of_mul_le_mul_left _ ha
  linarith

theorem outer_variance (Y2 Y4 V : ℝ) (low : 1/4 ≤ Y2)
    (high : Y4 ≤ 1/3) (trig : Y2 - Y4/3 ≤ V) :
    5/36 ≤ V := by linarith

theorem outer_retention (V W I loss : ℝ) (var : 5/36 ≤ V)
    (budget : I ≤ 1/3) (nn : 0 ≤ I) (gap : loss ≤ 191/2144)
    (unionBound : V-W ≤ I*loss) : 3*V < 4*W := by
  linarith only [var, budget, unionBound, mul_le_mul_of_nonneg_left gap nn]

/-- The influence dilution pays for itself in squared degree. -/
theorem degree_price (h V M R d : ℝ) (hv : 0 < V) (vmax : V ≤ 1)
    (low : V ≤ 2*h*M) (ratio : R*V^2 = h*d^2*M) : d^2 ≤ 2*R := by
  apply le_of_mul_le_mul_right _ (sq_pos_of_pos hv)
  linarith only [ratio, mul_le_mul_of_nonneg_left low (sq_nonneg d),
    mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_left vmax hv.le) (sq_nonneg d)]

end Response

#print axioms Response.recurrence
#print axioms Response.invariant
#print axioms Response.unit_bound
#print axioms Response.quotient
#print axioms Response.endpoint
#print axioms Response.kernel
#print axioms Response.positive_cut
#print axioms Response.bracket
#print axioms Response.decision
#print axioms Response.combine
#print axioms Response.separate
#print axioms Response.square_tail
#print axioms Response.padded_atom
#print axioms Response.sparse_defects
#print axioms Response.finite_field_test
#print axioms Response.cost
#print axioms Response.wide_atom
#print axioms Response.outer_variance
#print axioms Response.outer_retention
#print axioms Response.degree_price
