import Std
namespace Escape

structure Form where
  p : Int
  q : Int
  r : Int
  s : Int
  t : Int
  deriving DecidableEq

def value (f : Form) (u v : Int) :=
  u*f.p + v*f.q + (u*u)*f.r + (u*v)*f.s + (v*v)*f.t

def X : Form := ⟨-1,3,-3,0,0⟩
def Y : Form := ⟨1,-2,2,0,0⟩
def isBit (n : Int) := n = 0 ∨ n = 1

-- Four A differences on a single safe run plus one B and one C.
-- Coefficients are arbitrary integers, with no search bound.
def sample (f : Form) (a b c : Int) : Prop :=
  value f 65 4253 - value f 63 3996 = a ∧
  value f 63 3996 - value f 61 3747 = a ∧
  value f 61 3747 - value f 59 3506 = a ∧
  value f 59 3506 - value f 57 3273 = a ∧
  value f 65 4253 - value f 60 3626 = b ∧
  value f 75 5653 - value f 72 5211 = c

def dot (f : Form) (p q r s t : Int) :=
  p*f.p + q*f.q + r*f.r + s*f.s + t*f.t

private theorem difference (f : Form) (p q r s t u v w x y : Int) :
    dot f p q r s t - dot f u v w x y =
      dot f (p-u) (q-v) (r-w) (s-x) (t-y) := by
  simp only [dot, Int.sub_mul]
  omega

private theorem row (f : Form) (u v x y : Int) :
    value f u v - value f x y =
      dot f (u-x) (v-y) (u*u-x*x) (u*v-x*y) (v*v-y*y) :=
  difference f u v (u*u) (u*v) (v*v) x y (x*x) (x*y) (y*y)

private theorem subtract {f : Form} {p q r s t u v w x y z : Int}
    (h : dot f p q r s t = z) (g : dot f u v w x y = z) :
    dot f (p-u) (q-v) (r-w) (s-x) (t-y) = 0 := by
  rw [← difference, h, g, Int.sub_self]

private theorem settle {f : Form} {a b c : Int}
    (e6 : dot f 0 0 0 0 384 = 0)
    (e4 : dot f 0 0 0 48 11952 = 0)
    (e1 : dot f 0 8 8 1516 191986 = 0)
    (d1 : dot f 2 257 256 24697 2119993 = a)
    (d5 : dot f 5 627 625 58885 4940133 = b)
    (d6 : dot f 3 442 441 48783 4801888 = c) :
    f.t = 0 ∧ f.s = 0 ∧ f.r = -f.q ∧
    a = 2*f.p + f.q ∧ c = 3*f.p + f.q ∧ b = a + c := by
  have t : f.t = 0 := by
    clear e4 e1 d1 d5 d6
    simp [dot] at e6
    omega
  have s : f.s = 0 := by
    clear e1 d1 d5 d6 e6
    simp [dot,t] at e4
    omega
  have r : f.r = -f.q := by
    clear d1 d5 d6 e6 e4
    simp [dot,s,t] at e1
    omega
  clear e6 e4 e1
  simp [dot,t,s,r] at d1 d5 d6
  exact ⟨t,s,r,by omega,by omega,by omega⟩

set_option maxHeartbeats 900000 in
theorem coefficients (f : Form) (a b c : Int) (data : sample f a b c) :
    f.t = 0 ∧ f.s = 0 ∧ f.r = -f.q ∧
    a = 2*f.p + f.q ∧ c = 3*f.p + f.q ∧ b = a + c := by
  simp only [sample, row] at data
  obtain ⟨d1,d2,d3,d4,d5,d6⟩ := data
  have e1 : dot f 0 8 8 1516 191986 = 0 := subtract d1 d2
  have e2 : dot f 0 8 8 1468 180034 = 0 := subtract d2 d3
  have e3 : dot f 0 8 8 1420 168466 = 0 := subtract d3 d4
  have e4 : dot f 0 0 0 48 11952 = 0 := subtract e1 e2
  have e5 : dot f 0 0 0 48 11568 = 0 := subtract e2 e3
  have e6 : dot f 0 0 0 0 384 = 0 := subtract e4 e5
  exact settle e6 e4 e1 d1 d5 d6

def active (f : Form) (a b c : Int) :=
  sample f a b c ∧ isBit a ∧ isBit b ∧ isBit c ∧ a+b+c > 0

theorem identify (f : Form) (a b c : Int) (h : active f a b c) :
    (f = X ∧ a = 1 ∧ b = 1 ∧ c = 0) ∨
    (f = Y ∧ a = 0 ∧ b = 1 ∧ c = 1) := by
  obtain ⟨data,ha,hb,hc,positive⟩ := h
  obtain ⟨t,s,r,da,dc,db⟩ := coefficients f a b c data
  unfold isBit at ha hb hc
  cases f
  simp only [X,Y,Form.mk.injEq] at *
  omega

theorem noAffine (f : Form) (a b c : Int) (h : active f a b c) : f.r ≠ 0 := by
  rcases identify f a b c h with ⟨rfl,_⟩ | ⟨rfl,_⟩ <;> decide


theorem found : active X 1 1 0 ∧ active Y 0 1 1 := by
  unfold active sample isBit
  decide

-- Any covering family has an A-active witness and a C-active witness.
-- They must be the two different forms found by the search.
theorem cover (f g : Form) (b c a d : Int)
    (ha : active f 1 b c) (hc : active g a d 1) :
    f = X ∧ g = Y ∧ f ≠ g := by
  rcases identify f 1 b c ha with ⟨rfl,_⟩ | ⟨_,bad,_⟩
  · rcases identify g a d 1 hc with ⟨_,_,_,bad⟩ | ⟨rfl,_⟩
    · contradiction
    · decide
  · contradiction

-- LeanDuet comparison. Identify the same axis from positive evidence
-- of A consumption or from conservation under C. Both use the joint fit.
theorem viaSpend (f : Form) (a b c : Int) (fit : active f a b c)
    (spend : a = 1) (_keep : c = 0) : f = X := by
  rcases identify f a b c fit with h|h
  · exact h.1
  · have := h.2.1
    exact False.elim ((by decide : (0 : Int) ≠ 1) (this.symm.trans spend))

theorem viaKeep (f : Form) (a b c : Int) (fit : active f a b c)
    (_spend : a = 1) (keep : c = 0) : f = X := by
  rcases identify f a b c fit with h|h
  · exact h.1
  · have := h.2.2.2
    exact False.elim ((by decide : (1 : Int) ≠ 0) (this.symm.trans keep))

end Escape
