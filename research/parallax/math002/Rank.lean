import Moments

namespace Coherence
open Finset
variable {X S I : Type} [Fintype X] [Fintype S]

def synth (χ : S → X → ℝ) (a : S → ℝ) (x : X) := ∑ s, a s * χ s x
def rho (a : S → ℝ) (s t : S) := a s * a t

omit [Fintype S] in
lemma minor (a : S → ℝ) (s t u v : S) :
    rho a s t * rho a u v = rho a s v * rho a u t := by unfold rho; ring

lemma parseval [DecidableEq S] (p : X → ℝ) (χ : S → X → ℝ)
    (orth : ∀ s t, dot p (χ s) (χ t) = if s = t then 1 else 0) (a b : S → ℝ) :
    dot p (synth χ a) (synth χ b) = ∑ s, a s * b s := by
  calc
    _ = ∑ s, ∑ t, a s * b t * dot p (χ s) (χ t) := by
      unfold dot synth
      simp only [sum_mul, mul_sum]
      conv_rhs => rw [sum_comm]
      rw [sum_comm]
      refine sum_congr rfl fun s _ => ?_
      rw [sum_comm]
      refine sum_congr rfl fun t _ => sum_congr rfl fun x _ => ?_
      ring
    _ = _ := by simp [orth]

def corr (shift : S → S → S) (a : S → ℝ) (u : S) :=
  ∑ s, rho a s (shift s u)

omit [Fintype X] in
/-- Every square is synthesized from sums along XOR diagonals of rho. -/
lemma square (χ : S → X → ℝ) (shift : S → S → S)
    (flip : ∀ s t, shift s (shift s t) = t)
    (law : ∀ s u x, χ s x * χ (shift s u) x = χ u x)
    (a : S → ℝ) (x : X) :
    synth χ a x ^ 2 = synth χ (corr shift a) x := by
  unfold synth corr rho
  rw [sq, sum_mul]
  simp only [mul_sum, sum_mul]
  conv_rhs => rw [sum_comm]
  refine sum_congr rfl fun s _ => ?_
  refine sum_bij' (fun t _ => shift s t) (fun u _ => shift s u)
    (fun _ _ => mem_univ _) (fun _ _ => mem_univ _)
    (fun t _ => flip s t) (fun u _ => flip s u) ?_
  intro t _
  have h := law s (shift s t) x
  rw [flip] at h
  rw [flip, ← h]
  ring

lemma fourth [DecidableEq S] (p : X → ℝ) (χ : S → X → ℝ)
    (orth : ∀ s t, dot p (χ s) (χ t) = if s = t then 1 else 0)
    (shift : S → S → S) (flip : ∀ s t, shift s (shift s t) = t)
    (law : ∀ s u x, χ s x * χ (shift s u) x = χ u x) (a : S → ℝ) :
    moment p (synth χ a) 4 = ∑ u, (corr shift a u)^2 := by
  rw [show (∑ u, (corr shift a u)^2) = dot p (synth χ (corr shift a))
    (synth χ (corr shift a)) by rw [parseval p χ orth]; simp [sq]]
  refine sum_congr rfl fun x _ => ?_
  rw [← square χ shift flip law, ← sq, ← sq_abs, abs_pow, ← pow_mul]

lemma second [DecidableEq S] (p : X → ℝ) (χ : S → X → ℝ)
    (orth : ∀ s t, dot p (χ s) (χ t) = if s = t then 1 else 0) (a : S → ℝ) :
    moment p (synth χ a) 2 = ∑ s, (a s)^2 := by
  simpa [dot, moment, sq_abs, ← sq] using parseval p χ orth a a

/-- A spectral certificate. A and B are the derivative and its
degree-divided version. The analytic L1 estimate is an explicit premise. -/
theorem spectral [DecidableEq S] (p : X → ℝ) (hp : ∀ x, 0 ≤ p x)
    (χ : S → X → ℝ) (orth : ∀ s t, dot p (χ s) (χ t) = if s = t then 1 else 0)
    (shift : S → S → S) (flip : ∀ s t, shift s (shift s t) = t)
    (law : ∀ s u x, χ s x * χ (shift s u) x = χ u x)
    (s : Finset I) (A B : I → S → ℝ) {K M L : ℝ} (hk : 0 ≤ K) (hm : 0 ≤ M)
    (inf : ∀ i ∈ s, ∑ u, (A i u)^2 ≤ M)
    (energy : ∀ i ∈ s, ∑ u, (corr shift (B i) u)^2 ≤ K * (∑ u, (B i u)^2)^2)
    (budget : ∑ i ∈ s, moment p (synth χ (B i)) 1 ≤ L) :
    (∑ i ∈ s, ∑ u, A i u * B i u)^2 ≤ M * K * L^2 := by
  have h := captured s p hp (fun i => synth χ (A i)) (fun i => synth χ (B i))
    hk hm (by simpa only [second p χ orth] using inf)
    (by simpa only [fourth p χ orth shift flip law, second p χ orth] using energy) budget
  simpa only [parseval p χ orth] using h

end Coherence
#print axioms Coherence.spectral
