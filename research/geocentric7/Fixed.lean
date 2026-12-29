import Bounds
namespace Bounds

/-- Do the two profiles have a common transcript when they can each
    spend their error budget on arbitrary answers? -/
def collide : List Query → Profile → Profile → Nat → Nat → Prop
  | [], _, _, _, _ => True
  | j::js, x, y, e, f =>
    ∃ b, (ans x j ≠ b → e > 0) ∧ (ans y j ≠ b → f > 0) ∧
      collide js x y (dec x j b e) (dec y j b f)

def distance (qs : List Query) (x y : Profile) : Nat :=
  (qs.filter fun j => ans x j != ans y j).length

theorem overlap (qs : List Query) (x y : Profile) (e f : Nat) :
    collide qs x y e f ↔ distance qs x y ≤ e + f := by
  induction qs generalizing e f with
  | nil => simp [collide,distance]
  | cons j js ih =>
    rw [collide]
    have step : distance (j::js) x y = distance js x y + if ans x j = ans y j then 0 else 1 := by
      by_cases eq : ans x j = ans y j <;> simp [distance, eq]
    rw [step]
    simp only [Bool.exists_bool, ih, dec]
    cases a : ans x j <;> cases b : ans y j <;> simp <;> omega

def left (j : Query) : Profile :=
  if j < 3 then (⟨j.val%3, by omega⟩,0) else (0,⟨j.val%3, by omega⟩)
def right (j : Query) : Profile :=
  if j < 3 then (⟨j.val%3+1, by omega⟩,0) else (0,⟨j.val%3+1, by omega⟩)

theorem single : ∀ j k : Query, (ans (left j) k != ans (right j) k) = (k == j) := by decide

def enough (qs : List Query) (e : Nat) :=
  ∀ x y, x ≠ y → 2*e < distance qs x y

theorem fixed_lower (qs : List Query) (e : Nat) (h : enough qs e) :
    6*(2*e+1) ≤ qs.length := by
  have each (j : Query) : 2*e < qs.count j := by
    have ne := (by decide : ∀ i : Query, left i ≠ right i) j
    simpa [distance,single,List.count_eq_countP,List.countP_eq_length_filter] using h _ _ ne
  have total : qs.count 0 + qs.count 1 + qs.count 2 + qs.count 3 + qs.count 4 +
      qs.count 5 = qs.length := by
    clear each h
    induction qs with
    | nil => rfl
    | cons j js ih =>
      have cases' := (by decide : ∀ k : Query, k = 0 ∨ k = 1 ∨ k = 2 ∨
        k = 3 ∨ k = 4 ∨ k = 5) j
      rcases cases' with rfl|rfl|rfl|rfl|rfl|rfl <;> simp [List.count_cons] <;> omega
  have a := each 0
  have b := each 1
  have c := each 2
  have d := each 3
  have f := each 4
  have g := each 5
  omega

def schedule (e : Nat) : List Query := [0,1,2,3,4,5].flatMap (List.replicate (2*e+1))

theorem fixed_upper (e : Nat) :
    enough (schedule e) e ∧ (schedule e).length = 6*(2*e+1) := by
  constructor
  · intro x y ne
    have witness : ∃ j, ans x j ≠ ans y j := by
      apply Classical.byContradiction
      intro bad
      have same : ∀ j, ans x j = ans y j :=
        fun j => Classical.byContradiction fun z => bad ⟨j,z⟩
      exact ne ((by decide : ∀ a b c d : Fin 4, (∀ j, ans (a,b) j = ans (c,d) j) →
        (a,b) = (c,d)) x.1 x.2 y.1 y.2 same)
    obtain ⟨j, diff⟩ := witness
    have mem := (by decide : ∀ i : Query, i ∈ ([0,1,2,3,4,5] : List Query)) j
    obtain ⟨l,r,eq⟩ := List.append_of_mem mem
    unfold distance schedule
    rw [eq]
    simp [List.filter_replicate, diff]
    omega
  · simp [schedule]; omega

#print axioms overlap
#print axioms fixed_lower
#print axioms fixed_upper
end Bounds
