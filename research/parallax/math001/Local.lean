import Mathlib.Data.Bool.Basic

/-!
Exhaustive local proofs with the kernel. A true mark permits either
value. At a wing, the first mark covers a flip, the second an agreement.
-/
namespace Butterfly

abbrev Cell := Bool × Bool × Bool

def legal (x y : Bool) (c : Cell) : Prop :=
  (c.2.1 = false → c.1 = x) ∧ (c.2.2 = false → c.1 ≠ y)

def cost (c : Cell) : Nat := c.2.1.toNat + c.2.2.toNat

def transfer (x y : Bool) (c : Cell) : Cell :=
  match c with
  | (u,true,true) => (!u,true,true)
  | (_,false,true) => (!y,true,false)
  | (_,true,false) => (x,false,true)
  | other => other

theorem transfer_law : ∀ (x y : Bool) (c : Cell), legal x y c →
    legal x y (transfer x y c) ∧ transfer x y (transfer x y c) = c ∧
    cost (transfer x y c) = cost c ∧ (transfer x y c = c ↔ cost c = 0) ∧
    (cost c = 0 → x ≠ y) := by
  unfold legal
  rintro x y ⟨u,p,q⟩
  cases x <;> cases y <;> cases u <;> cases p <;> cases q <;> decide

/-- Original target bits, two marks, tag recording the identity of the
first target. A target swap also moves the payload for all other columns. -/
abbrev Pair := Bool × Bool × Bool × Bool × Bool

def pairLegal (x : Bool) (t : Pair) : Prop :=
  (t.2.2.1 = false → x ≠ t.1) ∧ (t.2.2.2.1 = false → (!x) ≠ t.2.1)

def paid (t : Pair) : Nat := t.2.2.1.toNat + t.2.2.2.1.toNat

def repair (t : Pair) : Pair :=
  let (a,b,p,q,i) := t
  if (p && q) || a == b then (b,a,p,q,!i) else (a,b,!p,!q,i)

theorem repair_law : ∀ (x : Bool) (t : Pair), pairLegal x t → 0 < paid t →
    pairLegal x (repair t) ∧ repair (repair t) = t ∧
    paid (repair t) = paid t ∧ repair t ≠ t := by
  unfold pairLegal
  rintro x ⟨a,b,p,q,i⟩
  cases x <;> cases a <;> cases b <;> cases p <;> cases q <;> cases i <;> simp [paid,repair]
end Butterfly

#print axioms Butterfly.transfer_law
#print axioms Butterfly.repair_law
