import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace Phase
open Finset
abbrev State := Bool × Bool × Bool
def A (x : State) : State := (!x.1, x.2)
def B (x : State) : State :=
  if x.1 then (true, x.2.1, !x.2.2) else (false, !x.2.1, x.2.2)

theorem closed (x : State) :
    B (B (A (A x))) = x ∧ B (A (B (A x))) = (x.1, !x.2.1, !x.2.2) := by
  rcases x with ⟨a,b,c⟩
  cases a <;> cases b <;> cases c <;> decide

theorem order (x : State) : B (A x) ≠ A (B x) := by
  rcases x with ⟨a,b,c⟩
  cases a <;> cases b <;> cases c <;> decide

/- Weighted moments on disjoint blocks. The two weights can be
signed, e.g. a Walsh character times uniform mass. -/
variable {I J : Type}

def moment (s : Finset I) (u x : I → ℝ) (j : ℕ) :=
  ∑ i ∈ s, u i * x i ^ j

theorem shift_zero (s : Finset I) (u x : I → ℝ) (z : ℝ) (n : ℕ)
    (h : ∀ a < n, moment s u x a = 0) :
    (∑ i ∈ s, u i * (x i+z)^n) = moment s u x n := by
  induction n generalizing u with
  | zero => simp [moment]
  | succ n ih =>
    have hs : ∀ i, u i * (x i+z)^(n+1) =
        (u i*x i)*(x i+z)^n + z*(u i*(x i+z)^n) := fun i => by ring
    have hx : ∀ a, moment s (fun i => u i*x i) x a = moment s u x (a+1) :=
      fun a => sum_congr rfl fun i _ => by ring
    simp only [hs, sum_add_distrib, ← mul_sum]
    rw [ih (fun i => u i*x i) (fun a ha => by rw [hx]; exact h _ (by omega)),
      ih u (fun a ha => h a (by omega)), h n (by omega), hx, mul_zero, add_zero]

theorem shift_linear (s : Finset I) (u x : I → ℝ) (z : ℝ) (r : ℕ)
    (h : ∀ a < r, moment s u x a = 0) :
    (∑ i ∈ s, u i * (x i+z)^(r+1)) =
      moment s u x (r+1) + (r+1:ℝ)*moment s u x r*z := by
  induction r generalizing u with
  | zero =>
    simp [moment, mul_add, sum_add_distrib, sum_mul]
  | succ r ih =>
    have hs : ∀ i, u i * (x i+z)^(r+1+1) =
        (u i*x i)*(x i+z)^(r+1) + z*(u i*(x i+z)^(r+1)) := fun i => by ring
    have hx : ∀ a, moment s (fun i => u i*x i) x a = moment s u x (a+1) :=
      fun a => sum_congr rfl fun i _ => by ring
    simp only [hs, sum_add_distrib, ← mul_sum]
    rw [ih (fun i => u i*x i) (fun a ha => by rw [hx]; exact h _ (by omega)),
      shift_zero s u x z _ h, hx, hx, Nat.cast_succ]
    ring

theorem top_step (s : Finset I) (t : Finset J) (u x : I → ℝ)
    (v y : J → ℝ) (r n : ℕ) (hn : n ≤ r+1)
    (old : ∀ a < r, moment s u x a = 0) (zero : ∑ j ∈ t, v j = 0) :
    (∑ j ∈ t, v j * ∑ i ∈ s, u i * (x i + y j)^n) =
    if n = r+1 then ((r:ℝ)+1)*moment s u x r*moment t v y 1 else 0 := by
  by_cases he : n = r+1
  · rw [if_pos he, he]
    simp only [shift_linear s u x _ r old, mul_add, sum_add_distrib, ← sum_mul, zero,
      zero_mul, zero_add]
    unfold moment
    rw [mul_sum (s := t)]
    exact sum_congr rfl fun j _ => by ring
  · have h : ∀ a < n, moment s u x a = 0 := fun a ha => old a (by omega)
    rw [if_neg he]
    simp only [shift_zero s u x _ n h, ← sum_mul, zero, zero_mul]

theorem phase_change (su cu sw cw : ℝ) :
    ((su*cw+cu*sw)-(-su*cw+cu*sw))^2 = 4*su^2*cw^2 := by ring

theorem pair_square (k : ℝ) :
    ((k+(k+2))^2+(k-(k+2))^2)/2 = k^2+(k+2)^2 := by ring

theorem perturb (x y u v : ℝ)
    (hx : |x| ≤ 1) (hy : |y| ≤ 1) (hu : |u| ≤ 1) (hv : |v| ≤ 1) :
    |(x-y)^2/4-(u-v)^2/4| ≤ |x-u|+|y-v| := by
  have h : |x-y+(u-v)| ≤ 4 := by
    rw [abs_le]
    rw [abs_le] at hx hy hu hv
    constructor <;> linarith
  have h' : |(x-y)-(u-v)| ≤ |x-u|+|y-v| := by
    rw [show x-y-(u-v) = (x-u)-(y-v) by ring]
    exact abs_sub _ _
  have hh := mul_le_mul h' h (abs_nonneg _) (add_nonneg (abs_nonneg _) (abs_nonneg _))
  rw [← abs_mul, show (x-y-(u-v))*(x-y+(u-v)) = ((x-y)^2/4-(u-v)^2/4)*4 by ring,
    abs_mul, abs_of_pos (by norm_num : (0:ℝ) < 4)] at hh
  linarith

theorem lift_influence (m a b : ℝ) (ha : 0 ≤ a) (hb : b ≤ 3)
    (h : 3*m ≤ a*b) : m ≤ a := by
  linarith [mul_le_mul_of_nonneg_left hb ha]

theorem prefix_tail (D V E k m p : ℝ)
    (h : D ≤ 2*(2*k^2*m+p*E))
    (hp : 4*(2*k^2*m) ≤ D) (hd : V ≤ D) :
    V ≤ 4*p*E := by linarith

theorem grid_peak (M inside : ℝ) (grid : inside ≤ 1)
    (slope : M-inside ≤ M/2) : M ≤ 2 := by linarith

theorem radial_cost (D tail r d t q L : ℝ)
    (hp : 0 ≤ q*L^2) (hr : 0 ≤ r*(t+2))
    (deg : r*(t+2) ≤ d) (mass : 1/8 ≤ D) (bad : tail ≤ 1/16)
    (central : (D-tail)*(q*L^2) ≤ 2*544^2*(r*(t+2))^2) :
    q*L^2 ≤ 32*544^2*d^2 := by
  have h := mul_le_mul_of_nonneg_right (show (1:ℝ)/16 ≤ D-tail by linarith) hp
  have g := mul_self_le_mul_self hr deg
  linarith

theorem ratio (D b B M V d : ℝ)
    (hm : D ≤ b*B*M) (hv : V^2 ≤ 1) (hd : 0 ≤ D) :
    d^2*D*V^2 ≤ b*B*(d^2*M) := by
  have a := mul_le_mul_of_nonneg_left hv (mul_nonneg (sq_nonneg d) hd)
  linarith [mul_le_mul_of_nonneg_left hm (sq_nonneg d)]

/-- A tower of r blocks with zero lower moments cannot lose its first
nonzero moment on adjoining a block of mean-zero weights. -/
theorem survives (s : Finset I) (t : Finset J) (u x : I → ℝ)
    (v y : J → ℝ) (r : ℕ) (old : ∀ a < r, moment s u x a = 0)
    (zero : ∑ j ∈ t, v j = 0) (a : moment s u x r ≠ 0) (b : moment t v y 1 ≠ 0) :
    (∑ j ∈ t, v j * ∑ i ∈ s, u i * (x i + y j)^(r+1)) ≠ 0 := by
  rw [top_step s t u x v y r _ (le_refl _) old zero, if_pos rfl]
  have h : (0:ℝ) < r+1 := by linarith [Nat.cast_nonneg (α := ℝ) r]
  exact mul_ne_zero (mul_ne_zero h.ne' a) b

theorem central_energy (s : Finset I) (w diff shift bad : I → ℝ) (L : ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i)
    (h : ∀ i ∈ s, (diff i)^2/4 ≤ bad i + L^2*((shift i)^2/4)) :
    (∑ i ∈ s, w i*((diff i)^2/4)) ≤ (∑ i ∈ s, w i*bad i)
      + L^2*(∑ i ∈ s, w i*((shift i)^2/4)) := by
  rw [mul_sum, ← sum_add_distrib]
  apply sum_le_sum
  intro i hi
  rw [mul_left_comm (L^2), ← mul_add]
  exact mul_le_mul_of_nonneg_left (h i hi) (hw i hi)

theorem tail_mass (z a b c D : ℝ)
    (h : z ≤ a+b+c) (hz : 0 ≤ z) (ha : 4*a ≤ z) (hb : 4*b ≤ z)
    (hd : D ≤ z^2) : D ≤ 4*c^2 := by
  have hc : z ≤ 2*c := by linarith
  nlinarith [mul_self_le_mul_self hz hc]

theorem variance_floor (x y : ℝ) (hx : |x| ≤ 1) (hy : |y| ≤ 1/2) :
    1/4 ≤ (1-x*y)/2 := by
  have h := mul_le_mul hx hy (abs_nonneg _) (by norm_num : (0:ℝ) ≤ 1)
  rw [← abs_mul] at h
  linarith [le_abs_self (x*y)]

end Phase

#print axioms Phase.closed
#print axioms Phase.order
#print axioms Phase.shift_zero
#print axioms Phase.shift_linear
#print axioms Phase.top_step
#print axioms Phase.phase_change
#print axioms Phase.pair_square
#print axioms Phase.perturb
#print axioms Phase.lift_influence
#print axioms Phase.prefix_tail
#print axioms Phase.grid_peak
#print axioms Phase.radial_cost
#print axioms Phase.ratio
#print axioms Phase.survives
#print axioms Phase.central_energy
#print axioms Phase.tail_mass
#print axioms Phase.variance_floor
