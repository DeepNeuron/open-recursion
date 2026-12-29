import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Optimal
open Finset
variable {X I J : Type}

/-- A one-sided wall only blocks directions pointing out at a contact. -/
theorem wall (a b : ℝ) (ha : a ≤ 1) (hb : a = 1 → b ≤ 0) :
    ∃ r : ℝ, 0 < r ∧ ∀ t : ℝ, 0 ≤ t → t ≤ r → a + t*b ≤ 1 := by
  by_cases h : b ≤ 0
  · exact ⟨1, one_pos, fun t ht _ => by linarith [mul_nonpos_of_nonneg_of_nonpos ht h]⟩
  have pos := lt_of_not_ge h
  have gap := lt_of_le_of_ne ha (fun e => h (hb e))
  refine ⟨(1-a)/b, div_pos (by linarith) pos, fun t _ ht => ?_⟩
  linarith [(le_div_iff₀ pos).mp ht]

def step (f h : X → ℝ) (t : ℝ) (x : X) := f x+t*(f x-h x)

def Inside (s : Finset X) (f : X → ℝ) := ∀ x ∈ s, -1 ≤ f x ∧ f x ≤ 1

def Separates (s : Finset X) (f h : X → ℝ) :=
  ∀ x ∈ s, (f x = 1 → 1 ≤ h x) ∧ (f x = -1 → h x ≤ -1)

/-- One positive radius works on every coordinate of a finite table. -/
theorem feasible (s : Finset X) (f h : X → ℝ) (box : Inside s f)
    (sep : Separates s f h) :
    ∃ r : ℝ, 0 < r ∧ ∀ t : ℝ, 0 ≤ t → t ≤ r → Inside s (step f h t) := by
  classical
  induction s using Finset.induction_on with
  | empty => exact ⟨1, one_pos, fun _ _ _ x hx => by simp at hx⟩
  | @insert x s _ ih =>
    have hx := box x (mem_insert_self x s)
    have hy := sep x (mem_insert_self x s)
    obtain ⟨r, hr, hs⟩ := ih (fun i hi => box i (mem_insert_of_mem hi))
      (fun i hi => sep i (mem_insert_of_mem hi))
    obtain ⟨p,hp,hup⟩ := wall (f x) (f x-h x) hx.2
      (fun e => by linarith [hy.1 e])
    obtain ⟨q,hq,hlo⟩ := wall (-f x) (h x-f x) (by linarith)
      (fun e => by linarith [hy.2 (by linarith)])
    refine ⟨min r (min p q), lt_min hr (lt_min hp hq), fun t ht htr i hi => ?_⟩
    rcases le_min_iff.mp htr with ⟨tr,tpq⟩
    rcases le_min_iff.mp tpq with ⟨tp,tq⟩
    rcases mem_insert.mp hi with e|hmem
    · subst i
      exact ⟨by unfold step; linarith only [hlo t ht tq], hup t ht tp⟩
    · exact hs t ht tr i hmem

/-- For any sublinear cost and any step-closed family of tables, at a
cost maximizer even an unbounded separator costs at least as much. -/
theorem extremal (s : Finset X) (F : (X → ℝ) → Prop) (P : (X → ℝ) → ℝ)
    (add : ∀ a b, P (fun x => a x + b x) ≤ P a + P b)
    (scale : ∀ (t : ℝ) (a : X → ℝ), 0 ≤ t → P (fun x => t*a x) = t*P a)
    (closed : ∀ a b t, F a → F b → F (step a b t))
    (f h : X → ℝ) (hf : F f) (hh : F h) (box : Inside s f)
    (top : ∀ a, F a → Inside s a → P a ≤ P f)
    (sep : Separates s f h) : P f ≤ P h := by
  obtain ⟨t,ht,ok⟩ := feasible s f h box sep
  have bound := top _ (closed f h t hf hh) (ok t ht.le le_rfl)
  have a := add (step f h t) (fun x => t*h x)
  have eq : (fun x => step f h t x + t*h x) = (fun x => (1+t)*f x) := by
    funext x
    unfold step
    ring
  rw [eq, scale _ _ (by linarith), scale _ h ht.le] at a
  apply le_of_mul_le_mul_left _ ht
  linarith only [a,bound]

/-- Cauchy for symmetric layer coefficients. w is the number of masks
at that level. -/
theorem dual (s : Finset I) (w c b : I → ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i)
    (margin : 1 ≤ ∑ i ∈ s, w i*c i*b i) :
    1 ≤ (∑ i ∈ s, w i*(c i)^2)*(∑ i ∈ s, w i*(b i)^2) := by
  have nn (u : I → ℝ) (i) (hi : i ∈ s) :=
    mul_nonneg (hw i hi) (sq_nonneg (u i))
  have cs : (∑ i ∈ s, w i*c i*b i)^2 ≤
      (∑ i ∈ s, w i*(c i)^2)*(∑ i ∈ s, w i*(b i)^2) :=
    sum_sq_le_sum_mul_sum_of_sq_eq_mul s (nn c) (nn b) (fun _ _ => by ring)
  exact le_trans (by simpa using pow_le_pow_left₀ zero_le_one margin 2) cs

/-- Matching certificates prove minimality against each rival separator. -/
theorem exactCost (s : Finset I) (w c h b : I → ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i)
    (tight : (∑ i ∈ s, w i*(c i)^2)*(∑ i ∈ s, w i*(b i)^2) = 1)
    (margin : 1 ≤ ∑ i ∈ s, w i*h i*b i) :
    ∑ i ∈ s, w i*(c i)^2 ≤ ∑ i ∈ s, w i*(h i)^2 := by
  have a := dual s w h b hw margin
  have p : 0 < ∑ i ∈ s, w i*(b i)^2 := by
    refine lt_of_le_of_ne (sum_nonneg fun i hi => mul_nonneg (hw i hi) (sq_nonneg _)) ?_
    intro e
    rw [← e, mul_zero] at tight
    exact zero_ne_one tight
  exact le_of_mul_le_mul_right (tight.le.trans a) p

/-- Equal sharing among k members is optimal for a transitive row
with uniform prices. The weights below may count entire orbits. -/
theorem uniformSplit (s : Finset I) (x : I → ℝ) (k c : ℝ)
    (count : (s.card : ℝ) = k) (split : ∑ i ∈ s, x i = c) :
    c^2 ≤ k * ∑ i ∈ s, (x i)^2 := by
  simpa [count, split] using sum_mul_sq_le_sq_mul_sq s (fun _ => (1:ℝ)) x

/-- A single group and one orbit. P is the product of falling
factorials, L the lower bound after one chosen slot is removed,
F the level factorial. U is its squared charge, R its squared
polarization row contribution. -/
theorem orbit (n P L F U R : ℝ) (hn : 0 < n) (hu : 0 ≤ U)
    (slots : n*L ≤ P) (count : U*P = n*F*R) : U*L ≤ F*R := by
  apply le_of_mul_le_mul_left _ hn
  linarith only [count, mul_le_mul_of_nonneg_left slots hu]

/-- Sum the per-orbit estimate before taking square roots. -/
theorem group (s : Finset I) (U R : I → ℝ) (L F C B a : ℝ)
    (hl : 0 < L) (ha : 0 ≤ a) (hb : 0 ≤ B)
    (factor : a^2*L = F)
    (rows : ∀ i ∈ s, U i*L ≤ F*R i)
    (charge : ∑ i ∈ s, U i = C^2)
    (polar : ∑ i ∈ s, R i = B^2) :
    C ≤ a*B := by
  have h := sum_le_sum rows
  rw [← sum_mul, ← mul_sum, charge, polar, ← factor] at h
  have q : C^2 ≤ (a*B)^2 := by
    apply le_of_mul_le_mul_right _ hl
    linarith only [h]
  by_contra! e
  exact (not_le.mpr (pow_lt_pow_left₀ e (mul_nonneg ha hb) (by decide : 2 ≠ 0))) q

/-- Cost estimate at one level, given the analytic row-sum bound. -/
theorem level (s : Finset I) (C B : I → ℝ) (a H target : ℝ)
    (ha : 0 ≤ a) (localBound : ∀ i ∈ s, C i ≤ a*B i)
    (mixed : ∑ i ∈ s, B i ≤ H) (budget : a*H ≤ target) :
    ∑ i ∈ s, C i ≤ target := by
  have h := sum_le_sum localBound
  rw [← mul_sum] at h
  exact h.trans ((mul_le_mul_of_nonneg_left mixed ha).trans budget)

theorem geometric (d q : ℝ) (hd : 0 ≤ d) (hq : 0 ≤ q) (half : q ≤ 1/2)
    (m : ℕ) : (∑ j ∈ range m, d*q^j) + 2*d*q^m ≤ 2*d := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [sum_range_succ, pow_succ]
    linarith only [ih, mul_le_mul_of_nonneg_left half (mul_nonneg hd (pow_nonneg hq m))]

theorem budget (d q : ℝ) (C : ℕ → ℝ) (m : ℕ) (hd : 0 ≤ d)
    (hq : 0 ≤ q) (half : q ≤ 1/2)
    (levels : ∀ j ∈ range m, C j ≤ d*q^j) :
    ∑ j ∈ range m, C j ≤ 2*d := by
  linarith only [sum_le_sum levels, geometric d q hd hq half m,
    mul_nonneg (mul_nonneg (by norm_num : (0:ℝ) ≤ 2) hd) (pow_nonneg hq m)]

/-- Weighted row pairing for an arbitrary predictor. B is a common
upper bound for the square root of each row's influence. -/
theorem pair (s : Finset J) (k b u : J → ℝ) (B C : ℝ)
    (hk : ∀ j ∈ s, 1 ≤ k j) (hb : 0 ≤ B) (hc : 0 ≤ C)
    (influence : ∑ j ∈ s, (b j)^2 ≤ B^2)
    (cost : ∑ j ∈ s, k j*(u j)^2 ≤ C^2) :
    ∑ j ∈ s, b j*u j ≤ B*C := by
  have u2 : ∑ j ∈ s, (u j)^2 ≤ C^2 := by
    exact le_trans (sum_le_sum fun j hj => le_mul_of_one_le_left
      (sq_nonneg (u j)) (hk j hj)) cost
  have bound := (sum_mul_sq_le_sq_mul_sq s b u).trans
    (mul_le_mul influence u2 (sum_nonneg fun _ _ => sq_nonneg _) (sq_nonneg _))
  rw [← mul_pow] at bound
  by_contra! h
  exact (not_le.mpr (pow_lt_pow_left₀ h (mul_nonneg hb hc) (by decide : 2 ≠ 0))) bound

/-- From a predictor with cost at most twice the degree and positive
covariance W, infer the influence inequality without stationarity. -/
theorem transfer (t : Finset I) (s : I → Finset J) (k b : J → ℝ)
    (u : I → J → ℝ) (C : I → ℝ) (W M B d : ℝ)
    (hw : 0 ≤ W) (hb : 0 ≤ B) (root : B^2 = M)
    (hk : ∀ i ∈ t, ∀ j ∈ s i, 1 ≤ k j) (hc : ∀ i ∈ t, 0 ≤ C i)
    (inf : ∀ i ∈ t, ∑ j ∈ s i, (b j)^2 ≤ B^2)
    (cost : ∀ i ∈ t, ∑ j ∈ s i, k j*(u i j)^2 ≤ (C i)^2)
    (total : ∑ i ∈ t, C i ≤ 2*d)
    (cov : W = ∑ i ∈ t, ∑ j ∈ s i, b j*u i j) :
    W^2 ≤ 4*d^2*M := by
  have h : W ≤ B*(2*d) := by
    rw [cov]
    calc
      _ ≤ ∑ i ∈ t, B*C i := sum_le_sum fun i hi =>
        pair _ _ _ _ _ _ (hk i hi) hb (hc i hi) (inf i hi) (cost i hi)
      _ = B*(∑ i ∈ t, C i) := (mul_sum _ _ _).symm
      _ ≤ _ := mul_le_mul_of_nonneg_left total hb
  rw [← root]
  linarith only [pow_le_pow_left₀ hw h 2]

/-- An exceptional set of at most d² coordinates costs only a constant
in the influence bound, even when the projected predictor has zero variance. -/
theorem exceptional (V W M A : ℝ) (hv : 0 ≤ V) (hu : V ≤ 1)
    (leak : V ≤ W + A*M) (est : W^2 ≤ 4*A*M) :
    V^2 ≤ 16*A*M := by
  rcases le_total (V/2) W with h|h
  · linarith only [est, pow_le_pow_left₀ (by linarith : 0 ≤ V/2) h 2]
  · linarith only [leak,h,mul_le_mul_of_nonneg_left hu hv,hv]

end Optimal

namespace Optimal
/-- Coefficient induction after bounding consecutive level ratios.
The analytic estimate supplies the recurrence starting at level one. -/
theorem decay (a : ℕ → ℝ) (d q : ℝ) (hq : 0 ≤ q)
    (base : a 0 ≤ d) (rec : ∀ j, a (j+1) ≤ q*a j) (j : ℕ) :
    a j ≤ d*q^j := by
  induction j with
  | zero => simpa using base
  | succ j ih =>
    rw [pow_succ]
    exact (rec j).trans ((mul_le_mul_of_nonneg_left ih hq).trans_eq (by ring))

theorem threshold (d N z : ℝ) (hd : 1 ≤ d)
    (big : 17*d^2 ≤ N) (hz : 0 < z) (square : z^2 = N-d+1) :
    2*d/z ≤ 1/2 := by
  apply (div_le_iff₀ hz).mpr
  by_contra! h
  have a : z < 4*d := by linarith
  have b := pow_lt_pow_left₀ a hz.le (by decide : 2 ≠ 0)
  linarith only [b, big, square, sq_nonneg (d-1), hd]

/-- Combine the geometric step with the width threshold. -/
theorem wide (a : ℕ → ℝ) (d N z : ℝ) (m : ℕ) (hd : 1 ≤ d)
    (big : 17*d^2 ≤ N) (hz : 0 < z) (square : z^2 = N-d+1)
    (base : a 0 ≤ d) (rec : ∀ j, a (j+1) ≤ (2*d/z)*a j) :
    ∑ j ∈ Finset.range m, a j ≤ 2*d := by
  have pos : 0 ≤ 2*d/z := div_nonneg (by linarith) hz.le
  exact budget d _ _ _ (by linarith) pos (threshold _ _ _ hd big hz square)
    (fun j _ => decay a d _ pos base rec j)
end Optimal

#print axioms Optimal.wall
#print axioms Optimal.feasible
#print axioms Optimal.extremal
#print axioms Optimal.dual
#print axioms Optimal.exactCost
#print axioms Optimal.uniformSplit
#print axioms Optimal.orbit
#print axioms Optimal.group
#print axioms Optimal.level
#print axioms Optimal.geometric
#print axioms Optimal.budget
#print axioms Optimal.pair
#print axioms Optimal.transfer
#print axioms Optimal.exceptional
#print axioms Optimal.decay
#print axioms Optimal.threshold
#print axioms Optimal.wide
