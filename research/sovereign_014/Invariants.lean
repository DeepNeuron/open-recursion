import Std

namespace Sovereign14

def sq (x : Int) := x*x

theorem sq_eq (x y : Int) (h : sq x = sq y) : x = y ∨ x = -y := by
  unfold sq at h
  have e : (x-y)*(x+y) = 0 := by
    simp only [Int.sub_mul, Int.mul_add, Int.mul_sub, Int.add_mul]
    simp only [Int.mul_comm]
    omega
  rcases Int.mul_eq_zero.mp e with a | a <;> omega

def total (u v : Int) := sq u + sq v + sq (u+v)
def signature (u v : Int) := (sq u - sq (u+v), sq u - sq v)
def norm (p : Int × Int) := (sq p.1 + sq p.2 + sq (p.1-p.2)) + (sq p.1 + sq p.2 + sq (p.1-p.2))

theorem traceIdentity (u v : Int) :
    sq (total u v) = norm (signature u v) := by
  simp only [total, norm, signature, sq, Int.mul_add, Int.add_mul, Int.mul_sub,
    Int.sub_mul]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

theorem nonneg (x : Int) : 0 ≤ x*x := by
  rcases Int.le_total 0 x with h | h
  · exact Int.mul_nonneg h h
  · exact Int.mul_nonneg_of_nonpos_of_nonpos h h

theorem positive (u v : Int) : 0 ≤ total u v := by
  unfold total sq
  have := nonneg u
  have := nonneg v
  have := nonneg (u+v)
  omega

/-- Equality of two learned scalars forces equality of all three distances. -/
theorem recover (u v x y : Int) (h : signature u v = signature x y) :
    sq u = sq x ∧ sq v = sq y ∧ sq (u+v) = sq (x+y) := by
  have ht : sq (total u v) = sq (total x y) := by
    rw [traceIdentity, traceIdentity, h]
  have t := sq_eq _ _ ht
  have l := positive u v
  have r := positive x y
  simp only [signature, Prod.mk.injEq] at h
  unfold total at t l r
  omega

def paired (u v x y : Int) := (u = x ∧ v = y) ∨ (u = -x ∧ v = -y)

theorem complete (u v x y : Int) :
    signature u v = signature x y ↔ paired u v x y := by
  constructor
  · intro e
    obtain ⟨h1,h2,h3⟩ := recover u v x y e
    have := sq_eq _ _ h1
    have := sq_eq _ _ h2
    have := sq_eq _ _ h3
    unfold paired
    omega
  · rintro (⟨rfl,rfl⟩ | ⟨rfl,rfl⟩)
    · rfl
    · unfold signature
      rw [show -x + -y = -(x+y) by omega]
      simp only [signature, sq, Int.neg_mul_neg]

def code (a b c : Int) := signature (b-a) (c-b)

/-- The two primitive rows in report.json, in the same order. -/
theorem rows (a b c : Int) :
    code a b c =
      (b*b-c*c-(a*b+a*b)+(a*c+a*c), a*a-c*c-(a*b+a*b)+(b*c+b*c)) := by
  simp only [code, signature, sq, Prod.mk.injEq, Int.sub_mul, Int.add_mul,
    Int.mul_add, Int.mul_sub]
  simp only [Int.mul_comm]
  omega

def same (a b c d e f : Int) : Prop :=
  (∃ k : Int, d = a+k ∧ e = b+k ∧ f = c+k) ∨
  (∃ k : Int, d = k-a ∧ e = k-b ∧ f = k-c)

theorem exactOrbit (a b c d e f : Int) :
    code a b c = code d e f ↔ same a b c d e f := by
  unfold code
  rw [complete]
  unfold paired
  constructor
  · rintro (h | h)
    · exact Or.inl ⟨d-a, by omega⟩
    · exact Or.inr ⟨d+a, by omega⟩
  · rintro (⟨k,h⟩ | ⟨k,h⟩) <;> omega

/-- Every observable invariant at fixed clock and units factors through code. -/
theorem sufficient {α : Type} (g : Int → Int → Int → α)
    (stable : ∀ a b c d e f, same a b c d e f → g a b c = g d e f) :
    ∃ decode : (Int × Int) → α, ∀ a b c, decode (code a b c) = g a b c := by
  classical
  let hits (s : Int × Int) := ∃ t : Int × Int × Int, code t.1 t.2.1 t.2.2 = s
  let pick (s : Int × Int) := if h : hits s then Classical.choose h else (0,0,0)
  refine ⟨fun s => g (pick s).1 (pick s).2.1 (pick s).2.2, ?_⟩
  intro a b c
  apply stable
  apply (exactOrbit _ _ _ _ _ _).mp
  have h : hits (code a b c) := ⟨(a,b,c), rfl⟩
  simp only [pick, dif_pos h]
  exact Classical.choose_spec h

/-- One integer homogeneous quadratic in the two displacements always collides. -/
def form (p q r u v : Int) := p*u*u + q*u*v + r*v*v

theorem oneFails (p q r : Int) : ∃ u v x y,
    form p q r u v = form p q r x y ∧ ¬paired u v x y := by
  by_cases h : p = 0
  · refine ⟨0,0,1,0,?_,?_⟩
    · simp [form, h]
    · unfold paired
      omega
  · refine ⟨q+1, -(p+p), q-1, -(p+p), ?_, ?_⟩
    · simp only [form, Int.add_mul, Int.sub_mul, Int.mul_add, Int.mul_sub,
        Int.mul_neg, Int.neg_mul, Int.mul_one, Int.one_mul, Int.neg_neg]
      simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
      omega
    · unfold paired
      omega

theorem driftingOrigin {α : Type} (g : Int → Int → Int → α)
    (stable : ∀ a b c x y z, g a b c = g (a+x) (b+y) (c+z)) (a b c : Int) :
    g a b c = g 0 0 0 := by
  simpa only [Int.add_right_neg] using stable a b c (-a) (-b) (-c)

end Sovereign14

namespace Sovereign14

/-- If at most e clean constraints vanished and at most e were inserted,
    a candidate breaking at least d originals loses to the true space.
    The numerical d for the Python design is a separate finite computation. -/
theorem consensusGap (d e lost broken cleanCost candidateCost : Nat)
    (margin : 2*e < d) (loss : lost ≤ e) (coverage : d ≤ broken)
    (trueBound : cleanCost ≤ e) (remaining : broken ≤ candidateCost + lost) :
    cleanCost < candidateCost := by omega

/-- A single new trusted link can force all constant-speed trips to look
    stationary for every homogeneous quadratic in the recovered family. -/
theorem poisoned (p q r : Int) (h : form p q r 1 1 = form p q r 0 0)
    (k : Int) : form p q r k k = form p q r 0 0 := by
  simp only [form, Int.mul_one, Int.mul_zero, Int.add_zero] at h ⊢
  rw [← Int.add_mul, ← Int.add_mul, ← Int.add_mul, ← Int.add_mul, h,
    Int.zero_mul, Int.zero_mul]

end Sovereign14

namespace Sovereign14

/-- Six of the 54 correspondences already force the full learned span.
    Coefficients multiply evaluated monomials, in menu order. -/
def poly (l m n p q r s t w a b c : Int) :=
  a*l + b*m + c*n + (a*a)*p + (b*b)*q + (c*c)*r +
  (a*b)*s + (a*c)*t + (b*c)*w

theorem identify (l m n p q r s t w : Int)
    (h : let f := poly l m n p q r s t w
         f (-1) (-1) (-1) = f 1 1 1 ∧
         f (-1) (-1) 0 = f 1 1 2 ∧
         f (-1) (-1) 0 = f 1 1 0 ∧
         f (-1) 0 (-1) = f 1 2 1 ∧
         f (-1) 0 (-1) = f 1 0 1 ∧
         f 0 (-1) (-1) = f 2 1 1) :
    l = 0 ∧ m = 0 ∧ n = 0 ∧
    2*p = -s-t ∧ 2*q = -s-w ∧ 2*r = -t-w := by
  simp only [poly, Int.reduceMul, Int.one_mul, Int.zero_mul, Int.neg_mul] at h
  omega

theorem span (p q r s t w a b c : Int)
    (hp : 2*p = -s-t) (hq : 2*q = -s-w) (hr : 2*r = -t-w) :
    let z := poly 0 0 0 p q r s t w a b c
    z+z = -s*sq (b-a) - t*sq (c-a) - w*sq (c-b) := by
  have ha := congrArg (fun x => a*a*x) (show p+p = -s-t by omega)
  have hb := congrArg (fun x => b*b*x) (show q+q = -s-w by omega)
  have hc := congrArg (fun x => c*c*x) (show r+r = -t-w by omega)
  simp only [poly, sq, Int.mul_zero, Int.mul_add, Int.mul_sub, Int.sub_mul,
    Int.neg_mul, Int.mul_neg] at ha hb hc ⊢
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm] at ha hb hc ⊢
  omega

end Sovereign14
