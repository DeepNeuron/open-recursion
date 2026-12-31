import Std

/-! Integer traces after centering and clearing common denominators.
Products are unnormalized second moments. Division is unnecessary. -/
namespace Grounding.Scatter

def dot (ticks : List T) (x y : T → Int) : Int :=
  (ticks.map (fun t => x t * y t)).sum

def mix (g : Int) (x n : T → Int) := fun t => g * x t + n t

theorem expand (ticks : List T) (x n m : T → Int) (g h : Int) :
    dot ticks (mix g x n) (mix h x m) =
      g*h*dot ticks x x + g*dot ticks x m + h*dot ticks n x + dot ticks n m := by
  induction ticks with
  | nil => simp [dot]
  | cons t ts ih =>
    simp only [dot,List.map_cons,List.sum_cons] at ih ⊢
    rw [ih]
    simp only [mix,Int.add_mul,Int.mul_add,Int.mul_assoc,Int.mul_left_comm,Int.mul_comm]
    omega

theorem cross (ticks : List T) (x n m : T → Int) (g h : Int)
    (xn : dot ticks n x = 0) (xm : dot ticks x m = 0) (nm : dot ticks n m = 0) :
    dot ticks (mix g x n) (mix h x m) = g*h*dot ticks x x := by
  rw [expand,xn,xm,nm]
  simp

theorem split_power (ticks : List T) (x n : T → Int) (g : Int)
    (nx : dot ticks n x = 0) (xn : dot ticks x n = 0) :
    dot ticks (mix g x n) (mix g x n) = g*g*dot ticks x x + dot ticks n n := by
  rw [expand,nx,xn]
  simp

/-- With a nonzero witness cross-moment the focal shared power is
uniquely determined, even though neither physical units nor gains are. -/
structure Moments (aa ab ac bc shared privatePower : Int) : Prop where
  diagonal : aa = shared + privatePower
  factor : ∃ g h k v : Int, shared = g*g*v ∧ ab = g*h*v ∧ ac = g*k*v ∧ bc = h*k*v

/-- Build the factorization from one common input and three mutually
orthogonal residuals, each orthogonal to the input. -/
theorem from_traces (ticks : List T) (x a b c : T → Int) (g h k : Int)
    (ax : dot ticks a x = 0) (xa : dot ticks x a = 0)
    (bx : dot ticks b x = 0) (xb : dot ticks x b = 0) (xc : dot ticks x c = 0)
    (ab : dot ticks a b = 0) (ac : dot ticks a c = 0) (bc : dot ticks b c = 0) :
    Moments (dot ticks (mix g x a) (mix g x a))
      (dot ticks (mix g x a) (mix h x b))
      (dot ticks (mix g x a) (mix k x c))
      (dot ticks (mix h x b) (mix k x c))
      (g*g*dot ticks x x) (dot ticks a a) :=
  ⟨split_power ticks x a g ax xa, g,h,k,dot ticks x x,rfl,
    cross ticks x a b g h ax xb ab, cross ticks x a c g k ax xc ac,
    cross ticks x b c h k bx xc bc⟩

theorem triangle {aa ab ac bc shared privatePower : Int}
    (h : Moments aa ab ac bc shared privatePower) : shared * bc = ab * ac := by
  obtain ⟨g,l,k,v,rfl,rfl,rfl,rfl⟩ := h.factor
  ac_rfl

theorem unique {aa ab ac bc s n t m : Int} (denom : bc ≠ 0)
    (one : Moments aa ab ac bc s n) (two : Moments aa ab ac bc t m) :
    s = t ∧ n = m := by
  have h := Int.eq_of_mul_eq_mul_right denom ((triangle one).trans (triangle two).symm)
  have := one.diagonal
  have := two.diagonal
  omega

end Grounding.Scatter
#print axioms Grounding.Scatter.expand
#print axioms Grounding.Scatter.unique
#print axioms Grounding.Scatter.from_traces
