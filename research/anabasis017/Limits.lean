import Memory
namespace Environment

-- Fix the peer. Trial coordinates are the reader's action and room light.
abbrev Trial := Bool × Bool
def contrast (t : Trial) : Surface := fun i => if i then t.1 != t.2 else t.2
def both : Surface := fun _ => true
def onlyY : Surface := fun i => i

theorem quiet (a b light : Bool) :
    contrast (a, light) false = contrast (b, light) false := rfl

theorem joint : required Prod.fst contrast both := by
  constructor
  · refine ⟨fun v => v false != v true, ?_⟩
    rintro ⟨a,l⟩
    cases a <;> cases l <;> rfl
  · intro i _ h
    cases i
    · have impossible := (separation _ _).mp h (false,false) (true,true) (by
        funext j
        cases j <;> rfl)
      contradiction
    · have impossible := (separation _ _).mp h (false,false) (true,false) (by
        funext j
        cases j <;> rfl)
      contradiction

-- Even all transfers at fixed light cannot identify whether X travels.
theorem matched (a b light : Bool) :
    transfer contrast both (a,light) (b,light) =
    transfer contrast onlyY (a,light) (b,light) := by
  funext i
  cases i <;> rfl

theorem contrastProbe :
    best contrast (false,false) (false,true) ∧
    transfer contrast both (false,false) (false,true) ≠
    transfer contrast onlyY (false,false) (false,true) := by
  constructor
  · intro a b
    change score _ _ ≤ 2
    unfold score
    split <;> split <;> decide
  · intro eq
    have : false = true := congrFun eq false
    contradiction

-- The proof depends on two surfaces. In a four-trial, three-surface room
-- one action writes all zeros. The other lights exactly one of three sites.
-- All three are needed. No pair differs at every necessary site.
def lamp (t : Fin 4) (i : Fin 3) : Bool := decide (t.val = i.val + 1)
def action (t : Fin 4) := decide (t.val ≠ 0)

theorem threeLimit :
    Reads action lamp ∧
    (∀ i : Fin 3, action 0 ≠ action i.succ ∧
      ∀ j, j ≠ i → lamp 0 j = lamp i.succ j) ∧
    (∀ a b, ¬∀ i, lamp a i ≠ lamp b i) := by
  refine ⟨⟨fun v => v 0 || v 1 || v 2, by decide⟩, by decide, by decide⟩

end Environment

#print axioms Environment.joint
#print axioms Environment.matched
#print axioms Environment.contrastProbe
#print axioms Environment.threeLimit
