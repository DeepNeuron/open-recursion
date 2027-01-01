import Grounding

namespace Grounding.Example

inductive Edge where
  | ab | ac | ba | bc | ca | cb
  deriving DecidableEq
open Edge
abbrev State := Nat × Nat × Nat

def source (x : State) : Edge → Nat
  | ab | ac => x.1
  | ba | bc => x.2.1
  | ca | cb => x.2.2

def step (x : State) (e : Edge) : State :=
  let (a,b,c) := x
  match e with
  | ab => (a-1,b+1,c)
  | ac => (a-1,b,c+1)
  | ba => (a+1,b-1,c)
  | bc => (a,b-1,c+1)
  | ca => (a+1,b,c-1)
  | cb => (a,b+1,c-1)

def walk (x : State) : List Edge → State → Prop
  | [], y => x = y
  | e :: es, y => 0 < source x e ∧ walk (step x e) es y

def legal (x : State) (p : List Edge) (y : State) :=
  x.1 + x.2.1 + x.2.2 = 6 ∧ p.Nodup ∧ walk x p y

theorem balance {x y : State} {p : List Edge} (h : walk x p y) :
    y.1 + p.count ab + p.count ac = x.1 + p.count ba + p.count ca := by
  induction p generalizing x with
  | nil => simp [walk] at h; simp [h]
  | cons e es ih =>
    rw [walk] at h
    have next := ih h.2
    have src := h.1
    cases e <;> simp [List.count_cons, step, source] at next src ⊢ <;> omega

theorem unit {p : List Edge} (nd : p.Nodup) (e : Edge) : p.count e ≤ 1 := by
  induction p with
  | nil => simp
  | cons a es ih =>
    obtain ⟨absent,tail⟩ := List.nodup_cons.mp nd
    by_cases eq : a = e
    · subst a; simp [List.count_eq_zero_of_not_mem absent]
    · rw [List.count_cons_of_ne eq]; exact ih tail

inductive Origin where
  | left | right | middle
  deriving DecidableEq
open Origin

def ids := [left, right, middle]
def report : Origin → State
  | left => (0,3,3)
  | right => (0,2,4)
  | middle => (2,2,2)

def fits (x : State) (g : Edge → Prop) (r : Nat) :=
  Survives ids (fun i => Explains legal x g (report i)) r

theorem from_zero {x y : State} {g : Edge → Prop} (h : Explains legal x g y)
    (zero : y.1 = 0) : x.1 ≤ 2 := by
  obtain ⟨p, ⟨_,nd,w⟩, _⟩ := h
  have := balance w
  have := unit nd ab
  have := unit nd ac
  omega

/-- This bound uses no target data and no upper bound on network size. -/
theorem historical_bound {x : State} {g : Edge → Prop} (h : fits x g 1) :
    x.1 ≤ 2 := by
  obtain ⟨dropped, small, retained⟩ := h
  by_cases l : left ∈ dropped
  · have r : right ∉ dropped := by
      intro r
      have big := subset_length (xs := [left,right]) (ys := dropped) (by decide)
        (by intro a ha; simp at ha; rcases ha with rfl | rfl <;> assumption)
      simp at big; omega
    exact from_zero (retained right (by simp [ids]) r) rfl
  · exact from_zero (retained left (by simp [ids]) l) rfl

theorem both_arrivals {x : State} {g : Edge → Prop} {p : List Edge}
    (past : fits x g 1) (now : legal x p (4,1,1)) :
    ba ∈ p ∧ ca ∈ p := by
  have bound := historical_bound past
  have h := balance now.2.2
  have := unit now.2.1 ba
  have := unit now.2.1 ca
  simp only [← List.count_pos_iff]
  dsimp at h
  omega

/-- The antecedents are realized even with no archive errors. -/
theorem witness :
    fits (2,2,2) (fun _ => True) 0 ∧
    legal (2,2,2) [ba,ca] (4,1,1) ∧ legal (2,2,2) [ca,ba] (4,1,1) := by
  refine ⟨⟨[], by decide, ?_⟩, ?_, ?_⟩
  · intro i _ _
    cases i with
    | left => exact ⟨[ab,ac], by simp [legal, report, walk, source, step], by simp⟩
    | right => exact ⟨[ab,ac,bc], by simp [legal, report, walk, source, step], by simp⟩
    | middle => exact ⟨[], by simp [legal, report, walk], by simp⟩
  all_goals simp [legal, walk, source, step]

/-- Two bad origins suffice to permit a static target. -/
theorem two_faults :
    fits (4,1,1) (fun _ => True) 2 ∧ legal (4,1,1) [] (4,1,1) := by
  refine ⟨⟨[left, right], by decide, ?_⟩, by simp [legal, walk]⟩
  intro i _ keep
  cases i with
  | left | right => simp at keep
  | middle => exact ⟨[ab,ac], by simp [legal, report, walk, source, step], by simp⟩

#print axioms historical_bound
#print axioms both_arrivals
#print axioms witness
#print axioms two_faults
end Grounding.Example
