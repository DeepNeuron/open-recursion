import Audit
open Audit

namespace Responsibility

def approvals : List Step → Nat
  | [] => 0
  | s :: ss => s.reply.toNat + approvals ss

-- Every subsequent question contains the already incorrect prefix.
theorem offPath (ss : List Step) (w : List Bool) (size : w.length = ss.length) :
    cost false ss w = approvals ss := by
  induction ss generalizing w with
  | nil => rfl
  | cons s ss ih =>
    cases w with
    | nil => simp at size
    | cons b bs =>
      simp at size
      rw [cost, approvals]
      cases e : s.reply <;> simp [ih bs size]

theorem first (s : Step) (ss : List Step) (b : Bool) (bs : List Bool)
    (size : bs.length = ss.length) (diff : s.bit ≠ b) (y z : Nat) :
    errors (s :: ss) (b :: bs) y z = 1 + approvals ss + y := by
  have ne : b :: bs ≠ draft (s :: ss) :=
    fun h => diff (List.cons.inj h).1.symm
  have h : (s.guess == b) ≠ s.reply := by
    rcases s with ⟨g,r⟩
    cases g <;> cases r <;> cases b <;> simp [Step.bit] at diff ⊢
  rw [errors, if_neg ne, cost]
  have d : (s.bit == b) = false := by
    cases e : s.bit <;> cases b <;> simp_all
  have f : ((s.guess == b) != s.reply) = true := by
    cases e : (s.guess == b) <;> cases r : s.reply <;> simp_all
  simp [d, f, offPath ss bs size]

theorem same (s : Step) (ss : List Step) (bs : List Bool) (y z : Nat) :
    errors (s :: ss) (s.bit :: bs) y z = errors ss bs y z := by
  have h : (s.guess == s.bit) = s.reply := by
    rcases s with ⟨g,r⟩
    cases g <;> cases r <;> rfl
  simp [errors, cost, h, draft]

-- If the next bit can differ, all possible continuations fit too.
theorem ceiling (ss : List Step) (w : List Bool) (size : w.length = ss.length)
    (y z : Nat) : errors ss w y z ≤ max z (1 + approvals ss + y) := by
  induction ss generalizing w with
  | nil => cases w <;> simp [errors, draft, cost] at size ⊢ <;> omega
  | cons s ss ih =>
    cases w with
    | nil => simp at size
    | cons b bs =>
      simp at size
      by_cases eq : s.bit = b
      · subst b
        rw [same, approvals]
        have := ih bs size
        omega
      · rw [first s ss b bs size eq, approvals]
        omega

def keep : List Step → Nat → List Bool
  | [], _ => []
  | s :: ss, y =>
    if 1 + approvals ss + y ≤ 2 then [] else s.bit :: keep ss y

-- An iff for the complete set of possible words, not only its longest
-- common prefix. No hidden relationship among withheld bits remains.
theorem exactSet (ss : List Step) (w : List Bool) (size : w.length = ss.length)
    (y z : Nat) (checks : y + z = 2) :
    errors ss w y z ≤ 2 ↔ keep ss y <+: w := by
  induction ss generalizing w with
  | nil =>
    rw [keep]
    simp at size
    subst w
    simp [errors, draft, cost]
    omega
  | cons s ss ih =>
    cases w with
    | nil => simp at size
    | cons b bs =>
      simp at size
      rw [keep]
      split
      · rename_i cut
        have bound : errors (s :: ss) (b :: bs) y z ≤ 2 := by
          by_cases eq : s.bit = b
          · subst b
            rw [same]
            have := ceiling ss bs size y z
            omega
          · rw [first s ss b bs size eq]
            omega
        simp [bound]
      · rename_i blocked
        rw [List.cons_prefix_cons]
        by_cases eq : s.bit = b
        · subst b
          rw [same]
          simp [ih bs size]
        · rw [first s ss b bs size eq]
          simp [eq, blocked]

-- All data replies, including false ones, stay in the observation.
-- A review explains answers under a supplied word without editing the past.
structure Observation where
  data : List Step
  check1 : Bool
  check2 : Bool

def marks : Bool → List Step → List Bool → List Bool
  | ok, s :: ss, b :: bs =>
    (((ok && (s.guess == b)) != s.reply) ::
      marks (ok && (s.bit == b)) ss bs)
  | _, _, _ => []

def reasons (o : Observation) (w : List Bool) :=
  let right := decide (w = draft o.data)
  marks true o.data w ++ [right != o.check1, right != o.check2]

theorem counted (ss : List Step) (w : List Bool) (ok : Bool) :
    ((marks ok ss w).filter id).length = cost ok ss w := by
  induction ss generalizing w ok with
  | nil => rfl
  | cons s ss ih =>
    cases w with
    | nil => rfl
    | cons b bs =>
      rw [marks,cost]
      cases e : ((ok && (s.guess == b)) != s.reply) <;> simp [ih, Nat.add_comm]

theorem explains (o : Observation) (w : List Bool) :
    let y := o.check1.toNat + o.check2.toNat
    ((reasons o w).filter id).length = errors o.data w y (2-y) := by
  simp only [reasons, List.filter_append, List.length_append, counted, errors]
  by_cases h : w = draft o.data <;> cases a : o.check1 <;>
    cases b : o.check2 <;> simp [h]

structure Review where
  source : String
  word : List Bool

def history (o : Observation) (rs : List Review) :=
  rs.map fun r => (r, reasons o r.word)

theorem appendPreserves (o : Observation) (rs more : List Review) :
    history o rs <+: history o (rs ++ more) := by
  rw [history, history, List.map_append]
  exact List.prefix_append _ _

-- Matching draft and retained prefix cannot reconstruct the check order.
def data₀ : List Step := [⟨false,true⟩,⟨false,true⟩,⟨false,true⟩,⟨false,false⟩]
def left : Observation := ⟨data₀,true,false⟩
def right : Observation := ⟨data₀,false,true⟩
theorem lostHistory :
    keep left.data (left.check1.toNat + left.check2.toNat) = [false,false] ∧
    keep right.data (right.check1.toNat + right.check2.toNat) = [false,false] ∧
    draft left.data = draft right.data ∧
    reasons left (List.replicate 4 false) = [false,false,false,true,true,false] ∧
    reasons right (List.replicate 4 false) = [false,false,false,true,false,true] := by decide

#print axioms exactSet
#print axioms explains
#print axioms appendPreserves
#print axioms lostHistory
end Responsibility
