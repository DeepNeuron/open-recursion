import Std

/-! One mode has a fixed spatial loading across sensors. Its amplitude
may vary arbitrarily from one exposure to the next. No stochastic assumptions. -/
namespace Reality

abbrev Vector := Nat → Int
structure Mode where
  load : Vector
  amp : Nat → Int

def mix : List Mode → Nat → Nat → Int
  | [], _, _ => 0
  | g :: gs, i, t => g.load i * g.amp t + mix gs i t

theorem mix_append (g h : List Mode) (i t : Nat) :
    mix (g ++ h) i t = mix g i t + mix h i t := by
  induction g with
  | nil => simp [mix]
  | cons x xs ih => simp [mix,ih,Int.add_assoc]

def negate (g : Mode) : Mode := ⟨g.load,fun t => -g.amp t⟩

theorem mix_neg (gs : List Mode) (i t : Nat) :
    mix (gs.map negate) i t = -mix gs i t := by
  induction gs with
  | nil => simp [mix]
  | cons x xs ih =>
    simp only [List.map_cons,mix,negate,ih,Int.mul_neg]
    omega

/-- Expose a factor with nonzero amplitude at a pivot exposure. -/
theorem pivot (gs : List Mode) (p : Nat) (nz : mix gs 0 p ≠ 0) :
    ∃ g hs, g.amp p ≠ 0 ∧ hs.length+1 = gs.length ∧
      ∀ i t, mix gs i t = mix (g :: hs) i t := by
  induction gs with
  | nil => simp [mix] at nz
  | cons x xs ih =>
    by_cases zero : x.amp p = 0
    · simp only [mix,zero,Int.mul_zero,Int.zero_add] at nz
      obtain ⟨g,hs,nonzero,len,eq⟩ := ih nz
      refine ⟨g,x :: hs,nonzero,by simp [len],?_⟩
      intro i t
      rw [mix,eq]
      simp only [mix]
      omega
    · exact ⟨x,xs,zero,rfl,fun _ _ => rfl⟩

/-- Adjacent row differences kill the chosen physical column.
A second elimination across times removes one nuisance mode. -/
def project (p : Nat) (x : Mode) : Mode :=
  ⟨fun i => x.load (i+1) - (p : Int)*x.load i, x.amp⟩

theorem mix_project (gs : List Mode) (p i t : Nat) :
    mix (gs.map (project p)) i t = mix gs (i+1) t - (p : Int)*mix gs i t := by
  induction gs with
  | nil => simp [mix]
  | cons x xs ih =>
    simp only [List.map_cons,mix,ih,project,Int.sub_mul,Int.mul_add,Int.mul_assoc]
    omega

def reduce (p : Nat) (g x : Mode) : Mode :=
  ⟨x.load,fun t => g.amp p*x.amp t - g.amp t*x.amp p⟩

theorem mix_reduce (gs : List Mode) (p : Nat) (g : Mode) (i t : Nat) :
    mix (gs.map (reduce p g)) i t = g.amp p*mix gs i t - g.amp t*mix gs i p := by
  induction gs with
  | nil => simp [mix]
  | cons x xs ih =>
    simp only [List.map_cons,mix,ih,reduce,Int.mul_sub,Int.mul_add,
      Int.mul_assoc,Int.mul_left_comm,Int.mul_comm]
    omega

theorem drop_pivot (hs : List Mode) (p i t : Nat) (g : Mode) :
    mix (hs.map (reduce p g)) i t =
      g.amp p*mix (g :: hs) i t - g.amp t*mix (g :: hs) i p := by
  rw [mix_reduce]
  simp only [mix,Int.mul_add,Int.add_mul,Int.mul_assoc,Int.mul_left_comm,Int.mul_comm]
  omega

end Reality
