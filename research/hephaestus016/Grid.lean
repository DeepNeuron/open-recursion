import History

namespace Standing.Grid

abbrev Point := Nat × Nat
def rel (p q : Point) : Bool := decide (q.1 ≤ p.1 ∧ p.2 ≤ q.2)

theorem law : OrderLaw rel := by
  constructor
  · intro x; simp [rel]
  · intro x y z xy yz
    simp only [rel, decide_eq_true_eq] at *
    omega

def grid : List Point :=
  (List.range' 1 8).flatMap fun g => (List.range' 1 8).map fun h => (g, h)

def yes : List Point := [(2,3), (4,5), (6,7)]
def no : List Point := [(2,2), (4,4), (6,6), (8,8)]
def target : Point := (3,7)

abbrev Feasible := Possible rel grid yes no target

theorem table : grid.length = 64 ∧ grid.Nodup ∧ target ∈ grid ∧
    target ∉ yes ∧ target ∉ no := by decide

theorem protect (errors k : Nat) : Feasible errors k true := by
  have h := closure_mono law yes
  refine ⟨close rel yes, close rel yes, h, h, ?_, ?_, by decide⟩
  · exact Nat.le_trans (by decide : mistakes yes no (close rel yes) ≤ 0) (Nat.zero_le _)
  · exact Nat.le_trans (by decide : distance grid (close rel yes) (close rel yes) ≤ 0)
      (Nat.zero_le _)

theorem clean (k : Nat) : Feasible 0 k false ↔ 8 ≤ k := by
  constructor
  · exact obstruction (by decide)
  · intro h
    exact witness law yes (by decide) (Nat.le_trans (by decide : bound rel grid yes target ≤ 8) h)

def dropMiddle : List Point := [(2,3), (6,7)]

theorem one_error (k : Nat) : Feasible 1 k false ↔ 4 ≤ k := by
  constructor
  · exact obstruction (by decide)
  · intro h
    exact witness law dropMiddle (by decide)
      (Nat.le_trans (by decide : bound rel grid dropMiddle target ≤ 4) h)

theorem two_errors (k : Nat) : Feasible 2 k false := by
  exact witness law [(2,3)] (by decide)
    (Nat.le_trans (by decide : bound rel grid [(2,3)] target ≤ 0) (Nat.zero_le k))

theorem single_edit_fails :
    let old := close rel yes
    let newRule := fun p => if p = target then false else old p
    distance grid old newRule = 1 ∧ ¬ Mono rel newRule := by
  refine ⟨by decide, ?_⟩
  intro h
  have bad := h (x := (4,5)) (y := target) (by decide) (by decide)
  revert bad
  decide

theorem observed_only : bound rel (yes ++ no) yes target = 2 := by decide

#print axioms table
#print axioms protect
#print axioms clean
#print axioms one_error
#print axioms two_errors
#print axioms single_edit_fails
#print axioms observed_only
end Standing.Grid
