import Margin

/-! Connect the three common trials to whole records. Either account
may discard one arbitrary setting and perturb each other coordinate. -/
namespace Reality.Margin

abbrev Record := Fin 5 → V
def plan (t : Fin 5) : V := match t.val with
  | 0 => ⟨0,0,1⟩
  | 1 => ⟨0,1,0⟩
  | 2 => ⟨1,0,1⟩
  | 3 => ⟨1,1,0⟩
  | _ => ⟨1,-1,-1⟩

def real (y : Record) (k floor : Nat) :=
  ∃ (a : V) (bad : Fin 5), ∀ t, t ≠ bad →
    ∃ (x u : Int) (e : V), floor ≤ x.natAbs ∧ small e k ∧
      (y t).x = x*(plan t).x - u*a.x - e.x ∧
      (y t).y = x*(plan t).y - u*a.y - e.y ∧
      (y t).z = x*(plan t).z - u*a.z - e.z

def fake (y : Record) (k : Nat) :=
  ∃ (b : V) (bad : Fin 5), ∀ t, t ≠ bad →
    ∃ (v : Int) (e : V), small e k ∧
      (y t).x = v*b.x + e.x ∧ (y t).y = v*b.y + e.y ∧ (y t).z = v*b.z + e.z

theorem common (i j : Fin 5) (P : V → Prop)
    (h : ∀ t, t ≠ i → t ≠ j → P (plan t)) : run P := by
  let good := fun t : Fin 5 => t ≠ i ∧ t ≠ j
  have cover : three (good 0) (good 1) (good 2) (good 3) (good 4) := by
    unfold three good
    omega
  have imp (t) (g : good t) := h t g.1 g.2
  change three (P (plan 0)) (P (plan 1)) (P (plan 2)) (P (plan 3)) (P (plan 4))
  unfold three at cover ⊢
  apply Or.imp _ _ cover
  all_goals repeat' first | apply Or.imp | apply And.imp | apply imp

theorem disjoint (y : Record) (k floor : Nat) (high : 14*k < floor)
    (signal : real y k floor) (artifact : fake y k) : False := by
  obtain ⟨a,i,ha⟩ := signal
  obtain ⟨b,j,hb⟩ := artifact
  apply noisy_separation a b k
  apply common i j
  intro t hi hj
  obtain ⟨x,u,e,big,he,ex,ey,ez⟩ := ha t hi
  obtain ⟨v,f,hf,fx,fy,fz⟩ := hb t hj
  unfold small at *
  exact ⟨x,u,v,⟨e.x+f.x,e.y+f.y,e.z+f.z⟩,by omega,by simp only [small]; omega,
    by simp only; omega,by simp only; omega,by simp only; omega⟩

def same (k : Int) (t : Fin 5) : V := match t.val with
  | 0 => ⟨-k,k,9*k⟩
  | 1 => ⟨0,0,0⟩
  | 2 => ⟨k,-k,-9*k⟩
  | 3 => ⟨14*k,14*k,0⟩
  | _ => ⟨-k,-13*k,-47*k⟩

theorem collision (k : Nat) : real (same k) k (14*k) ∧ fake (same k) k := by
  have cases5 (t : Fin 5) : t = 0 ∨ t = 1 ∨ t = 2 ∨ t = 3 ∨ t = 4 := by omega
  let l : Int := k
  constructor
  · refine ⟨⟨1,0,2⟩,1,?_⟩
    intro t good
    rcases cases5 t with rfl|rfl|rfl|rfl|rfl
    · refine ⟨14*l,2*l,⟨-l,-l,l⟩,?_⟩
      simp [same,plan,small,l] <;> omega
    · contradiction
    · refine ⟨14*l,12*l,⟨l,l,-l⟩,?_⟩
      simp [same,plan,small,l] <;> omega
    · refine ⟨14*l,0,⟨0,0,0⟩,?_⟩
      simp [same,plan,small,l] <;> omega
    · refine ⟨14*l,16*l,⟨-l,-l,l⟩,?_⟩
      simp [same,plan,small,l] <;> omega
  · refine ⟨⟨0,1,4⟩,3,?_⟩
    intro t good
    rcases cases5 t with rfl|rfl|rfl|rfl|rfl
    · refine ⟨2*l,⟨-l,-l,l⟩,?_⟩
      simp [same,small,l] <;> omega
    · refine ⟨0,⟨0,0,0⟩,?_⟩
      simp [same,small,l] <;> omega
    · refine ⟨-2*l,⟨l,l,-l⟩,?_⟩
      simp [same,small,l] <;> omega
    · contradiction
    · refine ⟨-12*l,⟨-l,-l,l⟩,?_⟩
      simp [same,small,l] <;> omega

end Reality.Margin
#print axioms Reality.Margin.disjoint
#print axioms Reality.Margin.collision
