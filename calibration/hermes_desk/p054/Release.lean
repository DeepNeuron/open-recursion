namespace Negation

-- Passing both edits forces different affirmative replies and different
-- negative replies. A fixed response to either wording cannot pass.
theorem blockPattern (x y z w : Bool) :
    (pair x y true && pair z w false) = true ↔
      x = true ∧ y = false ∧ z = false ∧ w = true := by
  cases x <;> cases y <;> cases z <;> cases w <;> decide

inductive Verdict where | supports | refutes | inconclusive deriving DecidableEq

def verdict (gain loss : Nat) :=
  if gain > loss then Verdict.supports
  else if loss > gain then Verdict.refutes else Verdict.inconclusive

theorem gainCriterion (gain loss retained : Nat) :
    verdict gain loss = .supports ↔ gain + retained > loss + retained := by
  unfold verdict
  split
  · simp_all
  · split <;> simp_all

theorem tied (n : Nat) : verdict n n = .inconclusive := by simp [verdict]

def transition (n before after neither gain loss both : Nat) : Bool :=
  neither + gain + loss + both == n && loss + both == before && gain + both == after

-- Full passes lie in the intersection of the two state-specific success sets.
-- For proofs only a subset of the failures participates in these blocks.
def feasible (positive negative cases blocks : Nat) : Bool :=
  blocks ≤ positive && blocks ≤ negative && positive + negative ≤ cases + blocks

-- With all three answers valid, count the common affirmative hit just once.
theorem sharedHit (a b c t : Bool) :
    (a == t).toNat + (b == !t).toNat + (c == !t).toNat =
      (a == t).toNat + (pair a b t).toNat + (pair a c t).toNat +
      (a != t && b == !t).toNat + (a != t && c == !t).toNat := by
  cases a <;> cases b <;> cases c <;> cases t <;> decide

def intersection (first second available : Nat) : Nat × Nat :=
  (first + second - available, min first second)

def triplesOK (a b p c d n total : Nat) : Bool :=
  let x := intersection a b p
  let y := intersection c d n
  x.1 + y.1 ≤ total && total ≤ x.2 + y.2

-- Connect the numeric response encoding used by the collector to the
-- four-answer criterion, including possible invalids.
theorem correctEncoding (r : Row) (a i f : Nat) :
    category r a i f = 0 ↔
      raw r a i 0 = (key a i).toNat ∧ raw r a i f = (!key a i).toNat := by
  unfold category
  cases key a i <;> simp
  all_goals repeat' split
  all_goals omega

theorem blockIff (r : Row) (a f i : Nat) (h : i ∈ anchors a) :
    block r a f i = true ↔
      (raw r a i 0 = 1 ∧ raw r a i f = 0) ∧
      (raw r a (i+4) 0 = 0 ∧ raw r a (i+4) f = 1) := by
  obtain ⟨hx, hy⟩ := oppositeKeys a i h
  simp [block, correctEncoding, hx, hy]
end Negation
