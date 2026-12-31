import Std
namespace Cave.Optics

/-- Squared inverse slope under a single flat refracting interface.
The two parameters are intercept and slope in squared offset. Use
common integer scales, with fixed units and a known optical axis. -/
def line (c m t : Int) := c + m*t

theorem identify {a b c m d n : Int} (distinct : a ≠ b)
    (first : line c m a = line d n a)
    (second : line c m b = line d n b) : c = d ∧ m = n := by
  unfold line at first second
  have cancel : (m-n)*(a-b) = 0 := by
    rw [Int.sub_mul,Int.mul_sub,Int.mul_sub]
    omega
  have ne : a-b ≠ 0 := by omega
  have eq : m = n := by have := (Int.mul_eq_zero.mp cancel).resolve_right ne; omega
  subst n
  exact ⟨by omega,rfl⟩

/-- Scaled squared ratio r, with scale s > 0. The intercept is
r times squared depth z. The slope is r-s. -/
theorem recover {a b s r z r' z' : Int} (distinct : a ≠ b) (valid : 0 < r)
    (first : line (r*z) (r-s) a = line (r'*z') (r'-s) a)
    (second : line (r*z) (r-s) b = line (r'*z') (r'-s) b) :
    r = r' ∧ z = z' := by
  obtain ⟨intercept,slope⟩ := identify distinct first second
  have eq : r = r' := by omega
  subst r'
  exact ⟨rfl,Int.eq_of_mul_eq_mul_left (by omega) intercept⟩

/-- Both worlds have apparent depth 12 at first order. With the
ratio squared scaled by 4, any nonzero squared offset reveals a difference. -/
theorem leave_axis (t : Int) :
    line (4*144) (4-4) t = line (9*64) (9-4) t ↔ t = 0 := by
  unfold line
  omega

end Cave.Optics
#print axioms Cave.Optics.recover
#print axioms Cave.Optics.leave_axis
