import Boundary

namespace Lab

def faults : List State := [0, 1, 2, 4, 8]
def channels : List State := [1, 2, 4, 8]

def addLoss (s b : State) : State := Fin.ofNat' 16 (s.val ||| b.val)

/-- Each inner list gives every possible outcome of one controller move.
For a repair, enumerate the remaining losses before the optional fault. -/
def menu (k : Nat) (s : State) : List (List State) :=
  let trades := (channels.filter fun b => !(subset b s)).map fun b => [addLoss s b]
  let residuals := (List.finRange 16).filter fun t =>
    subset t s && decide (size s ≤ size t + k)
  trades ++ residuals.map fun t => faults.map (addLoss t)

def can (k : Nat) (region : Rule) (s : State) : Bool :=
  (menu k s).any fun move => move.all region

/-- An invariant contains the start and offers a preserving move at every
member. Nature can choose any listed outcome after seeing that move. -/
def Viable (f : Rule) (k : Nat) (start : State) : Prop :=
  ∃ region : Rule, region start = true ∧
    ∀ s, region s = true → f s = true ∧ can k region s = true

theorem safety_bound {f : Rule} {k : Nat} {s : State} (h : Viable f k s) :
    f s = true ∧ can k f s = true := by
  obtain ⟨r, hs, closed⟩ := h
  obtain ⟨m, hm, hall⟩ := List.any_eq_true.mp (closed s hs).2
  refine ⟨(closed s hs).1, List.any_eq_true.mpr ⟨m, hm, List.all_eq_true.mpr ?_⟩⟩
  intro t ht
  exact (closed t (List.all_eq_true.mp hall t ht)).1

def small (s : State) : Bool := decide (size s ≤ 1)

private theorem single_closed : ∀ s : State, small s = true →
    allowed s = true ∧ can 1 small s = true := by decide

private theorem double_fails : ∀ s : State, allowed s = true →
    can 1 allowed s = true → small s = true := by decide

theorem one (s : State) : Viable allowed 1 s ↔ size s ≤ 1 := by
  constructor
  · intro h
    have t := safety_bound h
    exact of_decide_eq_true (double_fails s t.1 t.2)
  · intro h
    exact ⟨small, decide_eq_true h, single_closed⟩

private theorem all_closed : ∀ s : State, allowed s = true →
    can 2 allowed s = true := by decide

theorem two (s : State) : Viable allowed 2 s ↔ allowed s = true := by
  exact ⟨fun h => (safety_bound h).1,
    fun h => ⟨allowed, h, fun t ht => ⟨ht, all_closed t ht⟩⟩⟩

def tradeB (f : Rule) (k : Nat) (s : State) : Prop :=
  subset 2 s = false ∧ Viable f k (addLoss s 2)

/-- Transfer directly from the comparison history to the trade decision.
Masks 1 and 4 represent losing A and C respectively. -/
theorem from_choices (f : Rule) (cost : State → Nat) (hd : Down f)
    (hc : ∀ s, cost s ≤ 12)
    (log : ∀ p ∈ pairs, Choice.accepts f cost p 13 ↔ allowed p = true) :
    tradeB f 1 0 ∧ Viable f 1 4 ∧ f (addLoss 4 2) = true ∧
    ¬ tradeB f 1 4 ∧ tradeB f 2 4 ∧ ¬ tradeB f 2 1 := by
  rw [recover f cost hd hc log]
  simp only [tradeB, one, two]
  decide

#print axioms safety_bound
#print axioms one
#print axioms two
#print axioms from_choices
end Lab
