import Modes

namespace Reality

/-- Known relative coupling. The physical amplitude, including its sign,
can be different on every active trial. -/
def pattern (t i : Nat) : Int := (t : Int)^i

theorem diff (t i p : Nat) (x : Int) :
    pattern t (i+1)*x - (p : Int)*(pattern t i*x) =
      pattern t i * (((t : Int)-p)*x) := by
  simp only [pattern,Int.pow_succ,Int.sub_mul,Int.mul_sub,Int.mul_assoc,
    Int.mul_left_comm,Int.mul_comm]

/-- Fraction-free proof of independence. No determinant library or
assumed rank inequality. Only the first ts.length sensors are used. -/
theorem independent (ts : List Nat) (distinct : ts.Nodup)
    (gs : List Mode) (x : Nat → Int) (live : ∀ t ∈ ts, x t ≠ 0)
    (matches' : ∀ t ∈ ts, ∀ i < ts.length, mix gs i t = pattern t i * x t) :
    ts.length ≤ gs.length := by
  induction ts generalizing gs x with
  | nil => simp
  | cons p ts ih =>
    obtain ⟨absent,uniq⟩ := List.nodup_cons.mp distinct
    have nz : mix gs 0 p ≠ 0 := by
      rw [matches' p (by simp) 0 (by simp)]
      simpa [pattern] using live p (by simp)
    obtain ⟨g,hs,nonzero,len,eq⟩ := pivot gs p nz
    let ys := (hs.map (project p)).map (reduce p (project p g))
    let u := fun t : Nat => g.amp p * (((t : Int)-p)*x t)
    have ok : ∀ t ∈ ts, u t ≠ 0 := by
      intro t mem
      have ne : t ≠ p := by rintro rfl; exact absent mem
      exact Int.mul_ne_zero nonzero (Int.mul_ne_zero (by omega) (live t (by simp [mem])))
    have step (t : Nat) (mem : t ∈ p :: ts) (i : Nat) (bound : i < ts.length) :
        mix (project p g :: hs.map (project p)) i t =
          pattern t i * (((t : Int)-p)*x t) := by
      rw [← List.map_cons,mix_project,← eq,← eq,
          matches' t mem _ (by simp [bound]),matches' t mem _ (by simp; omega),diff]
    have fits (t : Nat) (mem : t ∈ ts) (i : Nat) (bound : i < ts.length) :
        mix ys i t = pattern t i * u t := by
      unfold ys u
      rw [drop_pivot,step t (by simp [mem]) i bound,step p (by simp) i bound]
      simp [project,Int.mul_left_comm]
    have h := ih uniq ys u ok fits
    simp only [ys,List.length_map] at h
    simp only [List.length_cons]
    omega

end Reality
#print axioms Reality.independent
