import Std
namespace Provisional

-- Label the k optional donors by a fixed ordering. A leaf outputs
-- their inclusion bits. Allow any binary questions in the lower bound.
inductive Decision where
  | answer (bits : List Bool)
  | ask (low high : Decision)
open Decision

def leaves : Decision → List (List Bool)
  | answer bs => [bs]
  | ask l r => leaves l ++ leaves r

def depth : Decision → Nat
  | answer _ => 0
  | ask l r => max (depth l) (depth r) + 1

theorem capacity (t : Decision) : (leaves t).length ≤ 2 ^ depth t := by
  induction t with
  | answer _ => simp [leaves,depth]
  | ask l r il ir =>
    have a : 2^depth l ≤ (2:Nat)^max (depth l) (depth r) :=
      Nat.pow_le_pow_right (by decide) (Nat.le_max_left _ _)
    have b : 2^depth r ≤ (2:Nat)^max (depth l) (depth r) :=
      Nat.pow_le_pow_right (by decide) (Nat.le_max_right _ _)
    simp only [leaves,List.length_append,depth,Nat.pow_succ]
    omega

def tails (bit : Bool) (xs : List (List Bool)) :=
  xs.filterMap (fun bs => match bs with
    | [] => none
    | b :: rest => if b = bit then some rest else none)

theorem forkBound (xs : List (List Bool)) :
    (tails false xs).length + (tails true xs).length ≤ xs.length := by
  unfold tails
  induction xs with
  | nil => simp
  | cons bs xs ih =>
    cases bs with
    | nil => simp; omega
    | cons b rest => cases b <;> simp <;> omega

def covers (k : Nat) (xs : List (List Bool)) :=
  ∀ bs : List Bool, bs.length = k → bs ∈ xs

theorem many (k : Nat) (xs : List (List Bool)) (h : covers k xs) :
    2^k ≤ xs.length := by
  induction k generalizing xs with
  | zero =>
    have e := h [] rfl
    cases xs <;> simp_all
  | succ k ih =>
    have side : ∀ b, covers k (tails b xs) := by
      intro b bs len
      unfold tails
      exact List.mem_filterMap.mpr ⟨b::bs, h _ (by simp [len]), by simp⟩
    have a := ih _ (side false)
    have b := ih _ (side true)
    have c := forkBound xs
    rw [Nat.pow_succ]
    omega

theorem minimum (t : Decision) (k : Nat) (all : covers k (leaves t)) : k ≤ depth t := by
  have bound := Nat.le_trans (many k _ all) (capacity t)
  by_cases h : k ≤ depth t
  · exact h
  have h' : (2:Nat)^(depth t+1) ≤ 2^k := Nat.pow_le_pow_right (by decide) (by omega)
  rw [Nat.pow_succ] at h'
  have : 0 < (2:Nat)^depth t := Nat.pow_pos (by decide)
  omega

-- One isolated source per query, in slot order.
def plan : Nat → List Bool → Decision
  | 0, acc => answer acc
  | k+1, acc => ask (plan k (acc ++ [false])) (plan k (acc ++ [true]))

def decode : Decision → List Bool → Option (List Bool)
  | answer a, [] => some a
  | ask l _, false::bs => decode l bs
  | ask _ r, true::bs => decode r bs
  | _, _ => none

theorem cost (k : Nat) (acc : List Bool) : depth (plan k acc) = k := by
  induction k generalizing acc <;> simp_all [plan,depth]

theorem exactRecovery (bs acc : List Bool) :
    decode (plan bs.length acc) bs = some (acc ++ bs) := by
  induction bs generalizing acc with
  | nil => simp [decode,plan]
  | cons b bs ih => cases b <;> simp [plan,decode,ih]

end Provisional
