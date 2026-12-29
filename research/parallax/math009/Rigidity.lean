import Discovery

namespace Rigidity
open Finset
variable {S I X : Type}

/-- A bounded per-bit price gives the load cap on a mask. -/
theorem loadCap (u : Finset I) (q : I → ℝ)
    (hq : ∀ i ∈ u, q i ≤ 2) :
    ∑ i ∈ u, q i ≤ 2 * (u.card : ℝ) := by
  calc
    _ ≤ ∑ _i ∈ u, (2:ℝ) := sum_le_sum hq
    _ = _ := by simp [mul_comm]

/-- k is the mask size, a its load, c the Fourier coefficient and b the
signed contact moment. -/
theorem mask (V k a c b : ℝ) (hk : 1 ≤ k)
    (lo : 0 ≤ a) (hi : a ≤ 2*k) (eq : V*b = (2-a)*c) :
    (V*b)^2/k ≤ 4*c^2+2*(a*c^2) := by
  rw [eq, mul_pow]
  apply (div_le_iff₀ (by linarith : 0 < k)).mpr
  have h : (2-a)^2 ≤ (4+2*a)*k := by
    linarith only [hk, lo, mul_le_mul_of_nonneg_left hi lo]
  linarith only [mul_le_mul_of_nonneg_right h (sq_nonneg c)]

/-- One entire row. The flip hypothesis is the sign-flip comparison
for this coordinate, scaled by V and with the original value removed. -/
theorem row (s : Finset S) (k a c b : S → ℝ) (V M : ℝ)
    (hk : ∀ j ∈ s, 1 ≤ k j)
    (lo : ∀ j ∈ s, 0 ≤ a j) (hi : ∀ j ∈ s, a j ≤ 2*k j)
    (eq : ∀ j ∈ s, V*b j = (2-a j)*c j)
    (inf : ∑ j ∈ s, (c j)^2 ≤ M)
    (flip : 0 ≤ ∑ j ∈ s, (2-a j)*(c j)^2) :
    ∑ j ∈ s, (V*b j)^2/k j ≤ 8*M := by
  have h : ∑ j ∈ s, (V*b j)^2/k j ≤
      ∑ j ∈ s, (4*(c j)^2+2*(a j*(c j)^2)) :=
    sum_le_sum fun j hj => mask _ _ _ _ _ (hk j hj) (lo j hj) (hi j hj) (eq j hj)
  simp_rw [sub_mul] at flip
  rw [sum_sub_distrib, ← mul_sum] at flip
  rw [sum_add_distrib, ← mul_sum, ← mul_sum] at h
  linarith only [h, flip, inf]

/-- Duality on a single row, with weights k and 1/k. -/
theorem pairing (s : Finset S) (k b u : S → ℝ) (B C : ℝ)
    (hk : ∀ j ∈ s, 1 ≤ k j) (hb : 0 ≤ B) (hc : 0 ≤ C)
    (moment : ∑ j ∈ s, (b j)^2/k j ≤ B^2)
    (cost : ∑ j ∈ s, k j*(u j)^2 ≤ C^2) :
    ∑ j ∈ s, b j*u j ≤ B*C := by
  have pos (j) (hj : j ∈ s) : 0 < k j := lt_of_lt_of_le zero_lt_one (hk j hj)
  have nn (j) (hj : j ∈ s) := mul_nonneg (pos j hj).le (sq_nonneg (u j))
  have cs : (∑ j ∈ s, b j*u j)^2 ≤
      (∑ j ∈ s, (b j)^2/k j)*(∑ j ∈ s, k j*(u j)^2) := by
    refine sum_sq_le_sum_mul_sum_of_sq_eq_mul s
      (fun j hj => div_nonneg (sq_nonneg _) (pos j hj).le) nn ?_
    intro j hj
    rw [mul_pow, ← mul_assoc, div_mul_cancel₀ _ (pos j hj).ne']
  have bound := cs.trans (mul_le_mul moment cost (sum_nonneg nn) (sq_nonneg _))
  rw [← mul_pow] at bound
  by_contra! h
  exact (not_le.mpr (pow_lt_pow_left₀ h (mul_nonneg hb hc) (by decide : 2 ≠ 0))) bound

/-- Contact margin lower bound, allowing a constant offset. -/
theorem margin (s : Finset X) (nu f h : X → ℝ) (z : ℝ)
    (nn : ∀ x ∈ s, 0 ≤ nu x) (prob : ∑ x ∈ s, nu x = 1)
    (balanced : ∑ x ∈ s, nu x*f x = 0)
    (sep : ∀ x ∈ s, 1 ≤ f x*(z+h x)) :
    1 ≤ ∑ x ∈ s, nu x*(f x*h x) := by
  have a : ∑ x ∈ s, nu x ≤ ∑ x ∈ s, (nu x*f x*z + nu x*(f x*h x)) := by
    refine sum_le_sum fun x hx => ?_
    linarith only [mul_le_mul_of_nonneg_left (sep x hx) (nn x hx)]
  rwa [prob, sum_add_distrib, ← sum_mul, balanced, zero_mul, zero_add] at a

/-- Combine all rows. b is the common signed contact spectrum, and
u gives a decomposition of the nonconstant part of the separator. -/
theorem certificate (t : Finset I) (s : I → Finset S) (k b : S → ℝ)
    (u : I → S → ℝ) (C : I → ℝ) (V M B : ℝ)
    (hv : 0 < V) (hb : 0 ≤ B) (root : B^2 = 8*M)
    (hk : ∀ i ∈ t, ∀ j ∈ s i, 1 ≤ k j) (hc : ∀ i ∈ t, 0 ≤ C i)
    (moment : ∀ i ∈ t, ∑ j ∈ s i, (V*b j)^2/k j ≤ 8*M)
    (cost : ∀ i ∈ t, ∑ j ∈ s i, k j*(u i j)^2 ≤ (C i)^2)
    (sep : 1 ≤ ∑ i ∈ t, ∑ j ∈ s i, b j*u i j) :
    V^2 ≤ 8*M*(∑ i ∈ t, C i)^2 := by
  have h : V ≤ B*(∑ i ∈ t, C i) := by
    calc
      V ≤ V*(∑ i ∈ t, ∑ j ∈ s i, b j*u i j) := le_mul_of_one_le_right hv.le sep
      _ = ∑ i ∈ t, ∑ j ∈ s i, (V*b j)*u i j := by simp_rw [mul_sum, mul_assoc]
      _ ≤ ∑ i ∈ t, B*C i := sum_le_sum fun i hi =>
        pairing _ _ _ _ _ _ (hk i hi) hb (hc i hi) (by rw [root]; exact moment i hi) (cost i hi)
      _ = _ := (mul_sum _ _ _).symm
  rw [← root, ← mul_pow]
  exact pow_le_pow_left₀ hv.le h 2

/-- Uniform-sign competitor at dimension d². The assumptions are just
the second and fourth moment checks and the pointwise input domain. -/
theorem waveVariance (s : Finset S) (w x : S → ℝ) (j : ℕ)
    (nn : ∀ i ∈ s, 0 ≤ w i) (hx : ∀ i ∈ s, x i ^ 2 ≤ 1/4)
    (second : ∑ i ∈ s, w i*(Discovery.width j*x i)^2 = 1/4)
    (fourth : ∑ i ∈ s, w i*(Discovery.width j*x i)^4 ≤ 3/16) :
    3/16 ≤ ∑ i ∈ s, w i*((Discovery.wave (x i) j).1)^2 := by
  have h : (∑ i ∈ s, (w i*(Discovery.width j*x i)^2 -
      w i*(Discovery.width j*x i)^4*(1/3))) ≤
      ∑ i ∈ s, w i*((Discovery.wave (x i) j).1)^2 := by
    refine sum_le_sum fun i hi => ?_
    have a := (Discovery.pointwise _ (show x i^2 < 1 by linarith [hx i hi]) j).2.2
    linarith only [mul_le_mul_of_nonneg_left a (nn i hi),
      mul_nonneg (nn i hi) (sq_nonneg ((Discovery.wave (x i) j).1-Discovery.width j*x i))]
  rw [sum_sub_distrib, second, ← sum_mul] at h
  linarith

theorem waveEdge (j : ℕ) (x y : ℝ) (hx : x^2 ≤ 1/4) (hy : y^2 ≤ 1/4)
    (step : (Discovery.width j)^4*(x-y)^2 = 1) :
    (Discovery.width j)^2 * (((Discovery.wave x j).1-(Discovery.wave y j).1)/2)^2 ≤ 1 := by
  have a := Discovery.edge x y hx hy j
  have h := mul_le_mul_of_nonneg_left a (sq_nonneg (Discovery.width j))
  linarith only [h,step]

/-- V, A=d²M describe a minimizer, W, B=d²M_wave its competitor. -/
theorem scale (V A W B : ℝ)
    (hv : 0 < V) (hu : V ≤ 1) (poincare : V ≤ A)
    (hw : 3/16 ≤ W) (edge : B ≤ 1) (opt : A*W^2 ≤ B*V^2) :
    9/256 ≤ V ∧ A ≤ 256/9 ∧ V^2 ≤ A ∧ 9*A ≤ 256*V^2 := by
  have q : 9*A ≤ 256*V^2 := by
    have s := pow_le_pow_left₀ (by norm_num : (0:ℝ) ≤ 3/16) hw 2
    linarith only [mul_le_mul_of_nonneg_left s (hv.le.trans poincare),
      opt, mul_le_mul_of_nonneg_right edge (sq_nonneg V)]
  refine ⟨?_, ?_, ?_, q⟩
  · apply le_of_mul_le_mul_right _ hv
    linarith
  · linarith only [q, pow_le_pow_left₀ hv.le hu 2]
  · linarith only [poincare, mul_le_mul_of_nonneg_left hu hv.le]

/-- For a Boolean base with positive dual density, t bounds sup distance,
e is mean absolute distance, g is perturbed variance, a is perturbed
maximum influence divided by the original maximum. -/
theorem strict (e t delta g a : ℝ) (he : 0 < e) (ht : e ≤ t)
    (close : 3*t < delta) (hg : 0 ≤ g) (upper : g ≤ 1)
    (variance : g ≤ 1-2*e+t*e) (price : 1-4*e+2*delta*e ≤ a) :
    g^2 < a := by
  by_cases small : g < 1-2*e
  · have q := pow_le_pow_left₀ hg small.le 2
    linarith only [q, price, mul_lt_mul_of_pos_right close he,
      mul_le_mul_of_nonneg_left ht he.le, sq_nonneg e]
  · have h : (1-g)^2 ≤ (2*e)^2 := pow_le_pow_left₀ (by linarith) (by linarith) 2
    linarith only [h, variance, price, mul_lt_mul_of_pos_right close he,
      mul_le_mul_of_nonneg_left ht he.le]

theorem selector (p z y : ℝ)
    (hp : p = 1 ∨ p = -1) (hz : z = 1 ∨ z = -1) (hy : y = 1 ∨ y = -1) :
    ((p*(1-z)+y*(1+z))/2)^2 = 1 := by
  rcases hp with rfl|rfl <;> rcases hz with rfl|rfl <;>
    rcases hy with rfl|rfl <;> norm_num

theorem gap (u : ℝ) (hu : 0 < u) (hi : u ≤ 1/4) :
    11/8 ≤ 2*(1-u)^2+(1-2*u)^2 ∧
    0 < 3-(2*(1-u)^2+(1-2*u)^2) ∧
    3-(2*(1-u)^2+(1-2*u)^2) ≤ 8*u := by
  constructor
  · linarith [sq_nonneg (1/4-u)]
  constructor
  · linarith [mul_le_mul_of_nonneg_left hi hu.le]
  · linarith [sq_nonneg u]

end Rigidity

#print axioms Rigidity.loadCap
#print axioms Rigidity.mask
#print axioms Rigidity.row
#print axioms Rigidity.pairing
#print axioms Rigidity.margin
#print axioms Rigidity.certificate
#print axioms Rigidity.waveVariance
#print axioms Rigidity.waveEdge
#print axioms Rigidity.scale
#print axioms Rigidity.strict
#print axioms Rigidity.selector
#print axioms Rigidity.gap

/-- p is the sole active influence. The two identified terms give a
normalized row lower bound within 18*t of three as t tends to zero. -/
theorem Rigidity.forcedLimit (p t : ℝ) (eq : p = 1/2+t)
    (pos : 0 < t) (small : t ≤ 1/8) :
    27/20 ≤ 6*(1-p)^2/p ∧ 3-18*t ≤ 6*(1-p)^2/p ∧ 6*(1-p)^2/p < 3 := by
  have hp : 0 < p := by linarith
  subst p
  rw [le_div_iff₀ hp, le_div_iff₀ hp, div_lt_iff₀ hp]
  refine ⟨?_, ?_, ?_⟩
  · linarith [sq_nonneg (1/8-t)]
  · linarith [sq_nonneg t]
  · linarith [mul_le_mul_of_nonneg_left small pos.le]
#print axioms Rigidity.forcedLimit
