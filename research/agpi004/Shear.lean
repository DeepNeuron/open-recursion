import Std

namespace Shear

-- true means cubic, false quadratic
def pow (p : Bool) (x : Int) := if p then x*x*x else x*x
def c (b : Int) (p : Bool) (k : Int) := (b-pow p 2)*k
def f (b : Int) (p : Bool) (k x v : Int) := b*v+c b p k*pow p x
def z (p : Bool) (k x v : Int) := v+k*pow p x

theorem inverse (p : Bool) (k x v : Int) : z p k x v - k*pow p x = v :=
  Int.add_sub_cancel ..

theorem scale (p : Bool) (x : Int) : pow p (2*x) = pow p 2 * pow p x := by
  cases p <;> simp only [pow, if_true, Bool.false_eq_true, if_false] <;> ac_rfl

theorem conjugate (b : Int) (p : Bool) (k x v : Int) :
    z p k (2*x) (f b p k x v) = b*z p k x v := by
  unfold z f c
  rw [scale, Int.sub_mul, Int.sub_mul, Int.mul_add,
      Int.mul_assoc b k, Int.mul_assoc (pow p 2) k,
      Int.mul_left_comm k (pow p 2)]
  omega

theorem recover (b : Int) (p r : Bool) (k l : Int)
    (hb : 9 ≤ b) (hk : 0 < k)
    (hc : c b p k = c b r l)
    (hd : c b p k * pow p 2 = c b r l * pow r 2) :
    p = r ∧ k = l := by
  have pos : 0 < b-pow p 2 := by cases p <;> simp [pow] <;> omega
  have nz := Int.mul_pos pos hk
  change 0 < c b p k at nz
  rw [← hc] at hd
  have eq := (Int.mul_eq_mul_left_iff (by omega : c b p k ≠ 0)).mp hd
  have h : p = r := by cases p <;> cases r <;> simp_all [pow]
  subst r
  exact ⟨rfl, (Int.mul_eq_mul_left_iff (by omega : b - pow p 2 ≠ 0)).mp hc⟩

-- Invertible re-encoding of existing observations preserves their fibers.
theorem recode {A B : Type} (encode : A → B) (undo : B → A)
    (inv : ∀ x, undo (encode x) = x) (x y : A) :
    encode x = encode y ↔ x = y := by
  constructor
  · intro h
    simpa only [inv] using congrArg undo h
  · exact congrArg encode

-- Witnesses at b=16, p=2, k=4, with readings (16,48,192), target 448.
inductive Mask where
  | empty | B | C | D | BC | BD | CD | full
  deriving DecidableEq, Repr
open Mask
def cost : Mask → Nat
  | empty => 0
  | B | C | D => 1
  | BC | BD | CD => 2
  | full => 3

def agrees (m : Mask) (b : Int) (p : Bool) (k : Int) : Bool :=
  let u := f b p k 0 1 == 16
  let v := f b p k 1 0 == 48
  let w := f b p k 2 0 == 192
  match m with
  | empty => true
  | B => u
  | C => v
  | D => w
  | BC => u && v
  | BD => u && w
  | CD => v && w
  | full => u && v && w

theorem base : agrees full 16 false 4 ∧ f 16 false 4 3 1 = 448 := by decide
theorem unseen : agrees empty 17 false 4 ∧ f 17 false 4 3 1 ≠ 448 := by decide

-- Choose a shared alternative for the one possible pair in a cheap plan.
-- Its local gain can still adapt to every singleton elsewhere.
def power (r : Mask) := r == BC || r == BD
def factor (r : Mask) : Int := if r == BC then 6 else 3
def gain (r m : Mask) : Int :=
  if r == BC then (if m == D then 12 else 16)
  else if r == BD then (if m == C then 24 else 16)
  else (if m == B then 16 else 20)

def Covers (r m : Mask) := cost m ≤ 1 ∨ (cost m = 2 ∧ r = m)
theorem rival (r m : Mask) (h : Covers r m) :
    let b := gain r m
    let p := power r
    let k := factor r
    (9 ≤ b ∧ b ≤ 24) ∧ (1 ≤ k ∧ k ≤ 6) ∧ agrees m b p k ∧ f b p k 3 1 ≠ 448 := by
  cases r <;> cases m <;> simp [Covers,cost] at h <;> decide

def budget (ms : List Mask) := (ms.map cost).sum

theorem covered (s : List Mask) (hs : ∀ m ∈ s, 1 ≤ cost m) : s.length ≤ budget s := by
  induction s with
  | nil => simp
  | cons b u hu =>
    simp only [List.forall_mem_cons] at hs
    have h := hu hs.2
    simp only [budget,List.map_cons,List.sum_cons,List.length_cons] at h ⊢
    omega

theorem all_single (ms : List Mask) (hn : ∀ m ∈ ms, 1 ≤ cost m)
    (hc : budget ms ≤ ms.length) : ∀ m ∈ ms, cost m ≤ 1 := by
  induction ms with
  | nil => simp
  | cons a t ih =>
    simp only [List.forall_mem_cons] at hn ⊢
    simp only [budget,List.map_cons,List.sum_cons,List.length_cons] at hc
    have bound := covered t hn.2
    unfold budget at bound
    exact ⟨by omega, ih hn.2 (by unfold budget; omega)⟩

theorem shared_lower (ms : List Mask) (hn : ∀ m ∈ ms, 1 ≤ cost m)
    (hc : budget ms < ms.length + 2) : ∃ r, ∀ m ∈ ms, Covers r m := by
  induction ms with
  | nil => exact ⟨BC,by simp⟩
  | cons a t ih =>
    simp only [List.forall_mem_cons] at hn ⊢
    simp only [budget,List.map_cons,List.sum_cons,List.length_cons] at hc
    by_cases ha : cost a ≤ 1
    · obtain ⟨r,hr⟩ := ih hn.2 (by unfold budget; omega)
      exact ⟨r,Or.inl ha,hr⟩
    · have h := all_single t hn.2 (by unfold budget; omega)
      have tot := covered t hn.2
      unfold budget at tot
      exact ⟨a,Or.inr ⟨by omega,rfl⟩,fun m hm => Or.inl (h m hm)⟩

theorem independent_lower (ms : List Mask) (hc : budget ms < 3*ms.length) :
    ∃ m ∈ ms, Covers m m := by
  induction ms with
  | nil => simp [budget] at hc
  | cons a t ih =>
    simp only [budget,List.map_cons,List.sum_cons,List.length_cons] at hc
    by_cases ha : cost a < 3
    · exact ⟨a,by simp,by simp [Covers]; omega⟩
    · obtain ⟨m,h,hm⟩ := ih (by unfold budget; omega)
      exact ⟨m,List.mem_cons_of_mem _ h,hm⟩

-- At b=10 the wrong polynomial x+2x³ agrees on both calibration transitions.
def aliasForecast (x v : Int) := 10*(v+(x+2*x*x*x))-(2*x+2*(2*x)*(2*x)*(2*x))
theorem alias_trap :
    aliasForecast 0 1 = f 10 false 2 0 1 ∧ aliasForecast 1 0 = f 10 false 2 1 0 ∧
    aliasForecast 2 0 = f 10 false 2 2 0 ∧ aliasForecast 3 1 ≠ f 10 false 2 3 1 := by decide
theorem projection : z false 4 1 0 = z false 4 0 4 ∧
    f 16 false 4 1 0 ≠ f 16 false 4 0 4 := by decide
theorem resonance (k : Int) : 1 + k*(2*2) ≠ 4*k := by omega

-- Post-registration result. A second known gain and one more C
-- measurement separate all cubics with zero constant term.
def q (a d e x : Int) := a*x+d*(x*x)+e*(x*x*x)
def out (a d e b x : Int) := b*q a d e x - q a d e (2*x)

theorem two_gain (a d e u v w b g : Int) (hne : b ≠ g)
    (first : out a d e b 1 = out u v w b 1)
    (second : out a d e b 2 = out u v w b 2)
    (extra : out a d e g 1 = out u v w g 1) :
    a = u ∧ d = v ∧ e = w := by
  unfold out at *
  have h : (b-g)*q a d e 1 = (b-g)*q u v w 1 := by
    rw [Int.sub_mul, Int.sub_mul]
    omega
  have h1 := (Int.mul_eq_mul_left_iff (by omega : b-g ≠ 0)).mp h
  rw [h1] at first
  have h2 : q a d e 2 = q u v w 2 := by
    change q a d e (2*1) = q u v w (2*1)
    omega
  rw [h2] at second
  have h4 : q a d e 4 = q u v w 4 := by
    change q a d e (2*2) = q u v w (2*2)
    omega
  simp [q] at h1 h2 h4
  omega

#print axioms two_gain
#print axioms inverse
#print axioms scale
#print axioms conjugate
#print axioms recover
#print axioms recode
#print axioms base
#print axioms unseen
#print axioms rival
#print axioms covered
#print axioms all_single
#print axioms shared_lower
#print axioms independent_lower
#print axioms alias_trap
#print axioms projection
#print axioms resonance
end Shear
