import Prevention

namespace Prevention

abbrev Plan (G : Type) := List G × List G

def cost {G : Type} (p : Plan G) := max p.1.length p.2.length

variable {X G : Type} [DecidableEq X] [DecidableEq G] (o : OrderTest X) (a : Archive X G)

/-- Branch and bound. The initial bound is strictly above every panel cost. -/
def cheapest (b : Bool) : List (Plan G) → Nat → Nat
  | [], best => best
  | p :: ps, best =>
    let next := if cost p < best ∧ check o a p.1 p.2 b = true then cost p else best
    cheapest b ps next

theorem cheapest_exact (b : Bool) (plans : List (Plan G)) (best k : Nat) :
    cheapest o a b plans best ≤ k ↔
      best ≤ k ∨ ∃ p ∈ plans, cost p ≤ k ∧ World o a p.1 p.2 b := by
  induction plans generalizing best with
  | nil => simp [cheapest]
  | cons p ps ih =>
    rw [cheapest, ih]
    simp only [List.mem_cons, or_and_right, exists_or, exists_eq_left]
    rw [← or_assoc, ← check_exact]
    apply or_congr_left
    split
    · rename_i h
      exact ⟨fun le => .inr ⟨le, h.2⟩, fun h' =>
        h'.elim (fun w => Nat.le_trans (Nat.le_of_lt h.1) w) And.left⟩
    · rename_i h
      exact ⟨Or.inl, fun h' => h'.elim id fun w => by
        have : ¬ cost p < best := fun lt => h ⟨lt, w.2⟩
        exact Nat.le_trans (Nat.le_of_not_lt this) w.1⟩

abbrev Load := Nat × Nat

def productOrder : OrderTest Load where
  le p q := decide (p.1 ≤ q.1 ∧ p.2 ≤ q.2)
  refl _ := by simp
  trans := by
    intro x y z h g
    simp only [decide_eq_true_eq] at *
    exact ⟨Nat.le_trans h.1 g.1, Nat.le_trans h.2 g.2⟩

def masks : List (List Nat) := [[], [0], [1], [2], [0,1], [0,2], [1,2], [0,1,2]]
def jointPlans := masks.map fun d => (d,d)
def splitPlans := masks.flatMap fun u => masks.map fun v => (u,v)

def peers : List Load := [(0,1), (1,0), (1,2), (2,1)]

def decode (digits : List Nat) : Archive Load Nat where
  actual := (0,0)
  candidates := [(1,1), (2,0)]
  analogues := (peers.zip digits).filterMap fun (x, t) =>
    if t == 0 then none else some ((t-1)/2, x, t%2 == 0)
  traces := (digits.drop 4).filterMap fun t =>
    if t == 0 then none else some ((t-1)/2, if t%2 == 1 then (1,1) else (2,0))

def scores (digits : List Nat) : List Nat :=
  let c := cheapest productOrder (decode digits)
  [c false jointPlans 4, c true jointPlans 4, c false splitPlans 4, c true splitPlans 4]

end Prevention

open Prevention

def main : IO Unit := do
  for i in [0:117649] do
    let ds := [5,4,3,2,1,0].map fun n => i / 7^n % 7
    IO.println (String.join ((ds ++ scores ds).map toString))
