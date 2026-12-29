import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Discovery
open Finset

def shell (a b c d e f x y z : ℝ) : ℝ :=
  a*x^2 + b*y^2 + c*z^2 + 2*(d*x*y + e*x*z + f*y*z)

/-- Coordinates are physical (X/√3,Y/√3,Z). The five grouped endpoints
leave precisely the XY coefficient free. The new endpoint resolves it. -/
theorem identify (a b c d e f h : ℝ) (sign : h = 1 ∨ h = -1)
    (o : shell a b c d e f 0 0 1 = 1)
    (one : shell a b c d e f (1/2) 0 (1/2) = 1)
    (two : shell a b c d e f (1/2) 0 (-1/2) = 1)
    (ab : shell a b c d e f 0 (h/2) (1/2) = 1)
    (aab : shell a b c d e f 0 (h/2) (-1/2) = 1) :
    a = 3 ∧ b = 3 ∧ c = 1 ∧ e = 0 ∧ f = 0 ∧
    (shell a b c d e f (1/4) (h/2) (1/4) = 1 ↔ d = 0) := by
  rcases sign with rfl | rfl <;> unfold shell at * <;>
    refine ⟨?_, ?_, ?_, ?_, ?_, ⟨?_, ?_⟩⟩ <;> intros <;> linarith

theorem blind (x y z d : ℝ) (hb : x*y = 0) :
    shell 3 3 1 d 0 0 x y z = shell 3 3 1 0 0 0 x y z := by
  unfold shell
  rw [mul_assoc d, hb]
  ring

theorem preserve (x y z h : ℝ) (sign : h^2 = 1) :
    3*((x+z)/2)^2 + 3*y^2 + ((z-3*x)/2)^2 = 3*x^2 + 3*y^2 + z^2 ∧
    3*(-h*y)^2 + 3*(h*x)^2 + z^2 = 3*x^2 + 3*y^2 + z^2 := by
  constructor
  · ring
  · rw [mul_pow, neg_sq, mul_pow, sign]
    ring

/- Polynomial recurrence for sin((2j+1) arcsin x) and cos(2j arcsin x).
   The proof uses no transcendental functions. -/
def wave (x : ℝ) : ℕ → ℝ × ℝ
  | 0 => (x, 1)
  | j+1 =>
    let (s,c) := wave x j
    let b := c-2*x*s
    (s+2*x*b, b)

def energy (x s c : ℝ) := s^2 + c^2 - 2*x*s*c

theorem conserve (x : ℝ) (j : ℕ) :
    energy x (wave x j).1 (wave x j).2 = 1-x^2 := by
  induction j with
  | zero => simp only [wave, energy]; ring
  | succ j ih =>
    rw [← ih]
    simp only [wave, energy]
    ring

lemma limits (x : ℝ) (hx : x^2 < 1) (j : ℕ) :
    (wave x j).1^2 ≤ 1 ∧ (wave x j).2^2 ≤ 1 := by
  have h := conserve x j
  unfold energy at h
  constructor
  · apply le_of_mul_le_mul_left _ (sub_pos.mpr hx)
    nlinarith only [h, sq_nonneg ((wave x j).2-x*(wave x j).1)]
  · apply le_of_mul_le_mul_left _ (sub_pos.mpr hx)
    nlinarith only [h, sq_nonneg ((wave x j).1-x*(wave x j).2)]

def width (j : ℕ) : ℝ := 2*(j : ℝ)+1

lemma stepBounds (x : ℝ) (hx : x^2 < 1) (j : ℕ) :
    x * (wave x j).1 ≤ width j*x^2 ∧
    -(width j*x^2) ≤ x * (wave x j).1 ∧
    1-2*(j:ℝ)^2*x^2 ≤ (wave x j).2 ∧
    width j*x^2 - ((width j)^3-width j)/6*x^4 ≤ x * (wave x j).1 := by
  induction j with
  | zero =>
    simp only [wave, width, Nat.cast_zero]
    refine ⟨?_, ?_, ?_, ?_⟩ <;> nlinarith [sq_nonneg x]
  | succ j ih =>
    let s := (wave x j).1
    let c := (wave x j).2
    let b := (wave x (j+1)).2
    have hb : b = c-2*x*s := by simp only [b, c, s, wave]
    have hs : (wave x (j+1)).1 = s+2*x*b := by simp only [s, b, wave]
    have unit : b^2 ≤ 1 := (limits x hx (j+1)).2
    have hi : x^2*b ≤ x^2*1 :=
      mul_le_mul_of_nonneg_left (by nlinarith only [unit]) (sq_nonneg x)
    have lo : x^2*(-1) ≤ x^2*b :=
      mul_le_mul_of_nonneg_left (by nlinarith only [unit]) (sq_nonneg x)
    rcases ih with ⟨u,v,w,t⟩
    change x*s ≤ _ at u
    change _ ≤ x*s at v t
    change _ ≤ c at w
    have lower : 1-2*((j:ℝ)+1)^2*x^2 ≤ b := by
      unfold width at u
      linarith only [hb,u,w]
    have hl := mul_le_mul_of_nonneg_left lower (sq_nonneg x)
    rw [hs]
    unfold width at *
    rw [Nat.cast_succ]
    exact ⟨by linarith only [hi,u], by linarith only [lo,v],
      lower, by linarith only [hl,t]⟩

theorem pointwise (x : ℝ) (hx : x^2 < 1) (j : ℕ) :
    let y := (wave x j).1
    let z := width j*x
    y^2 ≤ 1 ∧ y^2 ≤ z^2 ∧ z^2-z^4/6 ≤ z*y := by
  have hk : 0 < width j := by unfold width; positivity
  rcases stepBounds x hx j with ⟨u,v,_,t⟩
  refine ⟨(limits x hx j).1, ?_, ?_⟩
  · by_cases h : x = 0
    · subst x
      have e : ∀ i, (wave 0 i).1 = 0 := by
        intro i
        induction i with
        | zero => rfl
        | succ i ih => simp [wave, ih]
      simp [e]
    · apply le_of_mul_le_mul_left _ (sq_pos_of_ne_zero h)
      linarith only [mul_nonneg (sub_nonneg.mpr u) (sub_nonneg.mpr v)]
  · linarith only [mul_le_mul_of_nonneg_left t hk.le,
      mul_nonneg (sq_nonneg (width j)) (sq_nonneg (x^2))]

variable {I : Type}

/-- z is the additive signal and p the block projection of the output.
Only a single projection identity is needed for the lower bound. -/
theorem capture (t : Finset I) (w y z p : I → ℝ) (a v b : ℝ)
    (hw : ∀ i ∈ t, 0 ≤ w i)
    (second : ∑ i ∈ t, w i*z i^2 = a)
    (fourth : ∑ i ∈ t, w i*z i^4 ≤ 4*a^2)
    (output : ∑ i ∈ t, w i*y i^2 = v)
    (mass : ∑ i ∈ t, w i*p i^2 = b)
    (proj : ∑ i ∈ t, w i*(p i*z i) = ∑ i ∈ t, w i*(y i*z i))
    (upper : ∀ i ∈ t, y i^2 ≤ z i^2)
    (lower : ∀ i ∈ t, z i^2-z i^4/6 ≤ z i*y i)
    (lo : 1/20 ≤ a) (hi : a ≤ 1/10) (contract : b ≤ v) :
    1/25 ≤ v ∧ v ≤ 1/10 ∧ 85*v ≤ 100*b := by
  have vu : v ≤ a := by
    rw [← output, ← second]
    exact sum_le_sum fun i h => mul_le_mul_of_nonneg_left (upper i h) (hw i h)
  have corr : (∑ i ∈ t, (w i*z i^2 - w i*z i^4 * (1/6))) ≤
      ∑ i ∈ t, w i*(y i*z i) := by
    refine sum_le_sum fun i h => ?_
    linarith only [mul_le_mul_of_nonneg_left (lower i h) (hw i h)]
  rw [sum_sub_distrib, ← sum_mul, second, ← proj] at corr
  have fit : ∑ i ∈ t, (w i*(p i*z i)*(2*(14/15)) - w i*z i^2*(14/15)^2)
      ≤ ∑ i ∈ t, w i*p i^2 := by
    refine sum_le_sum fun i h => ?_
    linarith only [mul_nonneg (hw i h) (sq_nonneg (p i - (14/15)*z i))]
  rw [sum_sub_distrib, ← sum_mul, ← sum_mul, second, mass] at fit
  have aux : 10*a^2 ≤ a := by nlinarith [mul_le_mul_of_nonneg_left hi (show 0 ≤ a by linarith)]
  have keep : 196*a ≤ 225*b := by linarith only [corr,fit,fourth,aux]
  exact ⟨by linarith, by linarith, by linarith⟩

/-- Insert the recurrence directly into the capture estimate. -/
theorem finiteWave (t : Finset I) (w x p : I → ℝ) (j : ℕ) (a v b : ℝ)
    (hw : ∀ i ∈ t, 0 ≤ w i) (hx : ∀ i ∈ t, x i ^ 2 < 1)
    (second : ∑ i ∈ t, w i*(width j*x i)^2 = a)
    (fourth : ∑ i ∈ t, w i*(width j*x i)^4 ≤ 4*a^2)
    (output : ∑ i ∈ t, w i*(wave (x i) j).1^2 = v)
    (mass : ∑ i ∈ t, w i*p i^2 = b)
    (proj : ∑ i ∈ t, w i*(p i*(width j*x i)) =
      ∑ i ∈ t, w i*((wave (x i) j).1*(width j*x i)))
    (lo : 1/20 ≤ a) (hi : a ≤ 1/10) (contract : b ≤ v) :
    1/25 ≤ v ∧ v ≤ 1/10 ∧ 85*v ≤ 100*b :=
  capture t w (fun i => (wave (x i) j).1) (fun i => width j*x i) p a v b
    hw second fourth output mass proj (fun i h => (pointwise _ (hx i h) j).2.1)
    (fun i h => (pointwise _ (hx i h) j).2.2) lo hi contract

/-- Transfer a bound on the amplified instance back to the seed. -/
theorem transfer (d k N M V v L c : ℝ)
    (hm : 0 ≤ M) (hc : 0 ≤ c) (hv : 1/25 ≤ v)
    (ratio : (k^2*V)^2 ≤ N^2/4) (hn : 0 < N)
    (edge : N^2*L ≤ k^2*M)
    (target : c*v^2 ≤ (k*d)^2*L) :
    4*c*V^2 ≤ 625*d^2*M := by
  have h1 : c ≤ 625*(k*d)^2*L := by
    have h : 1/625 ≤ v^2 := by nlinarith
    linarith only [mul_le_mul_of_nonneg_left h hc, target]
  apply le_of_mul_le_mul_left _ (sq_pos_of_ne_zero hn.ne')
  have h2 := mul_le_mul_of_nonneg_left h1 (mul_nonneg (sq_nonneg N) (sq_nonneg V))
  have h3 := mul_le_mul_of_nonneg_left edge (sq_nonneg (k*d*V))
  have h4 := mul_le_mul_of_nonneg_left ratio (mul_nonneg (sq_nonneg d) hm)
  linarith only [h2,h3,h4]

end Discovery
#print axioms Discovery.identify
#print axioms Discovery.blind
#print axioms Discovery.preserve
#print axioms Discovery.conserve
#print axioms Discovery.pointwise
#print axioms Discovery.capture
#print axioms Discovery.finiteWave
#print axioms Discovery.transfer

namespace Discovery

lemma coercive (x u v : ℝ) (hx : x^2 ≤ 1/4) :
    3*u^2 ≤ 4*energy x u v := by
  unfold energy
  linarith only [sq_nonneg (v-x*u), mul_le_mul_of_nonneg_right hx (sq_nonneg u)]

lemma energyAdd (x a b u v k t : ℝ) (hx : x^2 ≤ 1/4) (hk : 0 < k)
    (ha : energy x a b ≤ 3*k^2*t^2) (hu : energy x u v ≤ 12*t^2) :
    energy x (a+u) (b+v) ≤ 3*(k+2)^2*t^2 := by
  have e : 0 ≤ energy x (2*a-k*u) (2*b-k*v) := by
    linarith only [coercive x (2*a-k*u) (2*b-k*v) hx, sq_nonneg (2*a-k*u)]
  have h1 := mul_le_mul_of_nonneg_left ha (show 0 ≤ 2*(k+2) by linarith)
  have h2 := mul_le_mul_of_nonneg_left hu (show 0 ≤ k*(k+2) by positivity)
  apply le_of_mul_le_mul_left _ hk
  unfold energy at *
  linarith only [e,h1,h2]

lemma increment (x y s c r d k : ℝ) (hx : x^2 ≤ 1/4) (hk : 0 < k)
    (hr : r^2 ≤ 1) (hd : (d-2*y*r)^2 ≤ 1)
    (ih : energy x (s-r) (c-d) ≤ 3*k^2*(x-y)^2) :
    energy x (s+2*x*(c-2*x*s)-(r+2*y*(d-2*y*r))) (c-2*x*s-(d-2*y*r))
      ≤ 3*(k+2)^2*(x-y)^2 := by
  let b := c-d-2*x*(s-r)
  let a := s-r+2*x*b
  let u := 2*(x-y)*(d-2*y*r-2*x*r)
  let v := -2*(x-y)*r
  have ha : energy x a b ≤ 3*k^2*(x-y)^2 := by
    refine le_trans (le_of_eq ?_) ih
    unfold a b energy
    ring
  have ht : (d-2*y*r)^2+r^2-2*x*r*(d-2*y*r) ≤ 3 := by
    linarith only [sq_nonneg (d-2*y*r+2*x*r), hd, hr,
      mul_le_mul_of_nonneg_right hx (sq_nonneg r)]
  have hu : energy x u v ≤ 12*(x-y)^2 := by
    unfold u v energy
    linarith only [mul_le_mul_of_nonneg_right ht (sq_nonneg (x-y))]
  have h := energyAdd x a b u v k (x-y) hx hk ha hu
  refine le_trans (le_of_eq ?_) h
  unfold a b u v
  congr 1 <;> ring

/-- Squared Lipschitz bound on the half interval. -/
theorem edge (x y : ℝ) (hx : x^2 ≤ 1/4) (hy : y^2 ≤ 1/4) (j : ℕ) :
    ((wave x j).1-(wave y j).1)^2 ≤ 4*(width j)^2*(x-y)^2 := by
  have aux (i : ℕ) : energy x ((wave x i).1-(wave y i).1)
      ((wave x i).2-(wave y i).2) ≤ 3*(width i)^2*(x-y)^2 := by
    induction i with
    | zero =>
      simp only [wave, width, energy, Nat.cast_zero]
      linarith only [sq_nonneg (x-y)]
    | succ i ih =>
      have ly : y^2 < 1 := by linarith
      have hw : 0 < width i := by unfold width; positivity
      have h := increment x y _ _ _ _ _ hx hw (limits y ly i).1
        (show ((wave y i).2-2*y*(wave y i).1)^2 ≤ 1 from (limits y ly (i+1)).2) ih
      have eq : width (i+1) = width i+2 := by unfold width; rw [Nat.cast_succ]; ring
      rw [eq]
      exact h
  linarith only [coercive x ((wave x j).1-(wave y j).1)
    ((wave x j).2-(wave y j).2) hx, aux j]

end Discovery
#print axioms Discovery.edge
