import Std

/- PARALLAX II. ChatGPT GPT-6, requested by Deep Prasad, 2026-12-28.
   Limitation origin unknown. Integer certificates for the fixed-horizon rule. -/
namespace Paired
def prod : List Nat → Nat
  | [] => 1
  | x :: xs => x * prod xs

-- Peel out a factor below the target, retaining both sum and product.
theorem below (t : Nat) (xs : List Nat) (h : xs.sum < xs.length * t) :
    ∃ (y : Nat) (ys : List Nat), y < t ∧ xs.sum = y + ys.sum ∧ prod xs = y * prod ys ∧
      xs.length = ys.length + 1 := by
  induction xs with
  | nil => simp at h
  | cons a xs ih =>
    simp only [List.sum_cons, List.length_cons, Nat.add_mul, Nat.one_mul] at h
    by_cases ha : a < t
    · exact ⟨a, xs, ha, rfl, rfl, rfl⟩
    obtain ⟨y, ys, hy, hs, hp, hl⟩ := ih (by omega)
    refine ⟨y, a :: ys, hy, ?_, ?_, ?_⟩
    · simp only [List.sum_cons, hs]; omega
    · simp only [prod, hp]; ac_rfl
    · simp [hl]

theorem above (t : Nat) (xs : List Nat) (h : xs.length * t < xs.sum) :
    ∃ (y : Nat) (ys : List Nat), t < y ∧ xs.sum = y + ys.sum ∧ prod xs = y * prod ys ∧
      xs.length = ys.length + 1 := by
  induction xs with
  | nil => simp at h
  | cons a xs ih =>
    simp only [List.sum_cons, List.length_cons, Nat.add_mul, Nat.one_mul] at h
    by_cases ha : t < a
    · exact ⟨a, xs, ha, rfl, rfl, rfl⟩
    obtain ⟨y, ys, hy, hs, hp, hl⟩ := ih (by omega)
    refine ⟨y, a :: ys, hy, ?_, ?_, ?_⟩
    · simp only [List.sum_cons, hs]; omega
    · simp only [prod, hp]; ac_rfl
    · simp [hl]

theorem balance (x y t : Nat) (hx : t ≤ x) (hy : y ≤ t) :
    x * y ≤ t * (x + y - t) := by
  let d := x - t
  have e : x = t + d := by unfold d; omega
  have f : x + y - t = y + d := by unfold d; omega
  rw [f, e, Nat.add_mul, Nat.mul_add, Nat.mul_comm d y]
  exact Nat.add_le_add_left (Nat.mul_le_mul_right d hy) _

-- Each factor can have a different expectation. Only the average is bounded.
theorem mean_bound (t n : Nat) (xs : List Nat) (len : xs.length = n)
    (h : xs.sum ≤ n * t) : prod xs ≤ t ^ n := by
  induction n generalizing xs with
  | zero =>
    have : xs = [] := List.eq_nil_of_length_eq_zero len
    simp [this, prod]
  | succ n ih =>
    cases xs with
    | nil => simp at len
    | cons x xs =>
      simp only [List.length_cons] at len
      have he : xs.length * t = n * t := by rw [show xs.length = n by omega]
      simp only [List.sum_cons, Nat.add_mul, Nat.one_mul] at h
      rw [prod, Nat.pow_succ, Nat.mul_comm (t ^ n)]
      by_cases hrest : xs.sum ≤ xs.length * t
      · by_cases hx : x ≤ t
        · exact Nat.mul_le_mul hx (ih xs (by omega) (by omega))
        obtain ⟨y, ys, hy, hs, hp, hl⟩ := below t xs (by omega)
        rw [hp, ← Nat.mul_assoc]
        refine Nat.le_trans (Nat.mul_le_mul_right _ (balance x y t (by omega) (by omega))) ?_
        rw [Nat.mul_assoc]
        exact Nat.mul_le_mul_left t (ih ((x + y - t) :: ys) (by simp; omega)
          (by rw [List.sum_cons]; omega))
      · obtain ⟨y, ys, hy, hs, hp, hl⟩ := above t xs (by omega)
        rw [hp, ← Nat.mul_assoc, Nat.mul_comm x y]
        refine Nat.le_trans (Nat.mul_le_mul_right _ (balance y x t (by omega) (by omega))) ?_
        rw [Nat.mul_assoc]
        exact Nat.mul_le_mul_left t (ih ((y + x - t) :: ys) (by simp; omega)
          (by rw [List.sum_cons]; omega))

inductive Outcome where | win | tie | loss
open Outcome

-- Nonnegative integer masses. For probabilities with common denominator q,
-- each row of three masses sums to q. The recursion forms the product law.
abbrev Row := Outcome → Nat
def average (r : Row) (f : Outcome → Nat) : Nat :=
  r win * f win + r tie * f tie + r loss * f loss

def total : List Row → (List Outcome → Nat) → Nat
  | [], f => f []
  | r :: rs, f => average r (fun x => total rs (fun xs => f (x :: xs)))

theorem linear (rs : List Row) (f g : List Outcome → Nat) (a b : Nat) :
    total rs (fun xs => a * f xs + b * g xs) = a * total rs f + b * total rs g := by
  induction rs generalizing f g with
  | nil => rfl
  | cons r rs ih =>
    simp only [total, average, ih, Nat.mul_add]
    ac_rfl

theorem mono (rs : List Row) (f g : List Outcome → Nat) (h : ∀ xs, f xs ≤ g xs) :
    total rs f ≤ total rs g := by
  induction rs generalizing f g with
  | nil => exact h []
  | cons r rs ih =>
    have step (x : Outcome) := Nat.mul_le_mul_left (r x)
      (ih (fun xs => f (x :: xs)) (fun xs => g (x :: xs)) (fun xs => h (x :: xs)))
    exact Nat.add_le_add (Nat.add_le_add (step win) (step tie)) (step loss)

theorem scale (rs : List Row) (f : List Outcome → Nat) (a : Nat) :
    total rs (fun xs => a * f xs) = a * total rs f := by
  simpa using linear rs f f a 0

theorem add (rs : List Row) (f g : List Outcome → Nat) :
    total rs (fun xs => f xs + g xs) = total rs f + total rs g := by
  simpa using linear rs f g 1 1

def wealth (f : Row) (xs : List Outcome) := prod (xs.map f)
theorem factorize (rs : List Row) (f : Row) :
    total rs (wealth f) = prod (rs.map (fun r => average r f)) := by
  induction rs with
  | nil => rfl
  | cons r rs ih =>
    have step (x : Outcome) : total rs (fun xs => wealth f (x :: xs)) =
        f x * prod (rs.map (fun s => average s f)) := by
      change total rs (fun xs => f x * wealth f xs) = _
      rw [scale, ih]
    simp only [total, average, step, List.map_cons, prod, Nat.add_mul, Nat.mul_assoc]

def Budget (rs : List Row) (t : Nat) (f : Row) :=
  (rs.map (fun r => average r f)).sum ≤ rs.length * t

theorem one (rs : List Row) (t : Nat) (f : Row) (h : Budget rs t f) :
    total rs (wealth f) ≤ t ^ rs.length := by
  rw [factorize]
  exact mean_bound t rs.length _ (List.length_map _) h

-- If an event triggers only when the four wealths sum to at least K,
-- its mass times K is bounded. For our test K = 8000 * 320^n and t = 320*q.
theorem four (rs : List Row) (t K : Nat) (a b c d : Row)
    (ha : Budget rs t a) (hb : Budget rs t b)
    (hc : Budget rs t c) (hd : Budget rs t d)
    (hit : List Outcome → Nat)
    (trigger : ∀ xs, K * hit xs ≤
      wealth a xs + wealth b xs + wealth c xs + wealth d xs) :
    K * total rs hit ≤ 4 * t ^ rs.length := by
  have h := mono rs _ _ trigger
  rw [scale, add, add, add] at h
  have A := one rs t a ha
  have B := one rs t b hb
  have C := one rs t c hc
  have D := one rs t d hd
  omega

-- False-positive budget in units of 1/2000. No independence across tests.
theorem envelope (mass old extra both : Nat) (u : both ≤ old + extra)
    (h : 2000 * old ≤ 24 * mass) (e : 2000 * extra ≤ mass) :
    80 * both ≤ mass := by omega

theorem preserves (old extra : Bool) (passed : old = true) :
    (old || extra) = true := by simp [passed]

-- Finite positive partial sum through order 12 for exp(119^2 / 3200).
def factorial : Nat → Nat
  | 0 => 1
  | n+1 => (n+1) * factorial n

def seriesSum (m : Nat) := ((List.range (m+1)).map fun j =>
  14161 ^ j * 3200 ^ (m-j) * (factorial m / factorial j)).sum

theorem reserve : 250 * 3200 ^ 12 * factorial 12 < 3 * seriesSum 12 := by decide

#print axioms mean_bound
#print axioms four
#print axioms envelope
#print axioms reserve
end Paired

namespace Paired
open Outcome
-- h = 20 + margin in twentieths (19, 20, 21).
def payoff (k h : Nat) : Row
  | win => 320 - k*h + k*40
  | tie => 320 - k*h + k*20
  | loss => 320 - k*h

def mass (r : Row) := r win + r tie + r loss
def shifted (r : Row) := r win * 40 + r tie * 20

theorem expand (rs : List Row) (k h : Nat) :
    (rs.map (fun r => average r (payoff k h))).sum =
    (320 - k*h) * (rs.map mass).sum + k * (rs.map shifted).sum := by
  induction rs with
  | nil => simp
  | cons r rs ih =>
    simp only [List.map_cons, List.sum_cons, ih]
    simp only [average, payoff, mass, shifted, Nat.mul_add]
    ac_rfl

theorem from_null (rs : List Row) (k h q : Nat) (safe : k*h ≤ 320)
    (denom : (rs.map mass).sum = rs.length * q)
    (null : (rs.map shifted).sum ≤ h * (rs.length * q)) :
    Budget rs (320*q) (payoff k h) := by
  unfold Budget
  rw [expand, denom]
  calc
    _ ≤ (320 - k*h) * (rs.length*q) + k * (h * (rs.length*q)) :=
      Nat.add_le_add_left (Nat.mul_le_mul_left k null) _
    _ = rs.length * (320*q) := by
      rw [← Nat.mul_assoc k h, ← Nat.add_mul, Nat.sub_add_cancel safe]
      ac_rfl

def term (w l k : Nat) :=
  (320 + 19*k)^w * (320 - 21*k)^l * (320-k)^(1600-w-l)
def support (w l : Nat) :=
  term w l 1 + term w l 2 + term w l 4 + term w l 8

set_option exponentiation.threshold 2000 in
theorem boundary : support 119 0 < 8000 * 320^1600 ∧
    8000 * 320^1600 ≤ support 120 0 := by decide

set_option exponentiation.threshold 2000 in
theorem equal_gain : 8000 * 320^1600 ≤ support 160 0 ∧
    support 800 640 < 8000 * 320^1600 := by decide

set_option exponentiation.threshold 2000 in
theorem standalone_miss : 899 - 700 = 199 ∧
    support 899 700 < 320 * 320^1600 := by decide

#print axioms from_null
#print axioms boundary
#print axioms equal_gain
#print axioms standalone_miss
end Paired
