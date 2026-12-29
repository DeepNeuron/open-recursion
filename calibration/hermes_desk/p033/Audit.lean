import Std

namespace Audit

-- A state is a four-bit mask of possible worlds. No depth bound on trees.
inductive Test | A | B | C deriving DecidableEq
open Test

structure Check where
  ones : Nat
  price : Nat

structure Menu where
  yes : Nat
  a : Check
  b : Check
  c : Check
  unknown : Nat

def get (g : Menu) : Test → Check
  | A => g.a
  | B => g.b
  | C => g.c

def answer (g : Menu) (t : Test) (i : Nat) := (get g t).ones.testBit i

inductive Tree
  | stop
  | ask (t : Test) (zero one : Tree)
open Tree

def transcript (g : Menu) (i : Nat) : Tree → List Bool
  | stop => []
  | ask t l r =>
      let bit := answer g t i
      bit :: (if bit then transcript g i r else transcript g i l)

theorem indistinguishable (g : Menu) (i j : Nat)
    (h : ∀ t, answer g t i = answer g t j) (tree : Tree) :
    transcript g i tree = transcript g j tree := by
  induction tree with
  | stop => rfl
  | ask t l r hl hr => simp only [transcript, h t, hl, hr]

theorem impossible (g : Menu) (i j : Nat)
    (h : ∀ t, answer g t i = answer g t j) (opp : g.yes.testBit i ≠ g.yes.testBit j)
    (tree : Tree) (judge : List Bool → Bool) :
    judge (transcript g i tree) ≠ g.yes.testBit i ∨
    judge (transcript g j tree) ≠ g.yes.testBit j := by
  rw [indistinguishable g i j h]
  by_cases hi : judge (transcript g j tree) = g.yes.testBit i
  · exact Or.inr (hi ▸ opp : judge (transcript g j tree) ≠ g.yes.testBit j)
  · exact Or.inl hi

def low (s : Nat) (c : Check) := s &&& (15 - c.ones)
def high (s : Nat) (c : Check) := s &&& c.ones

def uniform (s mask : Nat) := (s &&& mask == 0) || (s &&& mask == s)

def observe (g : Menu) (i : Nat) (s : Nat) (t : Test) :=
  if answer g t i then high s (get g t) else low s (get g t)

-- A world is unresolved iff both root verdicts occur in its entire signature class.
def ambiguity (g : Menu) : Nat :=
  ([0,1,2,3].map fun i =>
    let group := [A,B,C].foldl (observe g i) 15
    if uniform group g.yes then 0 else 2^i).sum

def ready (g : Menu) (s : Nat) :=
  (s &&& g.unknown == s) || ((s &&& g.unknown == 0) && uniform s g.yes)

def size (s : Nat) := [0,1,2,3].countP fun i => s.testBit i

def valid (g : Menu) : Tree → Nat → Bool
  | stop, s => ready g s
  | ask t l r, s => valid g l (low s (get g t)) && valid g r (high s (get g t))

def cost (g : Menu) : Tree → Nat → Nat
  | stop, _ => 0
  | ask t l r, s => size s * (get g t).price +
      cost g l (low s (get g t)) + cost g r (high s (get g t))

-- A subsolution is a lower bound even for repeated or uninformative queries.
def bound (v : List Nat) (s : Nat) := (v[s]?).getD 0

def localBound (g : Menu) (v : List Nat) (s : Nat) :=
  (!ready g s || bound v s == 0) &&
  [A,B,C].all fun t =>
    let c := get g t
    decide (bound v s ≤ size s * c.price + bound v (low s c) + bound v (high s c))

def certificate (g : Menu) (v : List Nat) :=
  (List.range 16).all (localBound g v)

theorem lower (g : Menu) (v : List Nat) (h : certificate g v = true)
    (tree : Tree) (s : Nat) (hs : s < 16) (ok : valid g tree s = true) :
    bound v s ≤ cost g tree s := by
  induction tree generalizing s with
  | stop =>
    have here := List.all_eq_true.mp h s (List.mem_range.mpr hs)
    change ready g s = true at ok
    simp [localBound, ok] at here
    simp [cost, here.1]
  | ask t l r hl hr =>
    have here := List.all_eq_true.mp h s (List.mem_range.mpr hs)
    have allTests := (Bool.and_eq_true_iff.mp here).2
    have step := List.all_eq_true.mp allTests t (by cases t <;> simp)
    have hstep : bound v s ≤ size s * (get g t).price +
        bound v (low s (get g t)) + bound v (high s (get g t)) := of_decide_eq_true step
    have children := Bool.and_eq_true_iff.mp (show (valid g l (low s (get g t)) &&
        valid g r (high s (get g t))) = true from ok)
    have left := hl _ (Nat.lt_of_le_of_lt Nat.and_le_left hs) children.1
    have right := hr _ (Nat.lt_of_le_of_lt Nat.and_le_left hs) children.2
    exact Nat.le_trans hstep (Nat.add_le_add (Nat.add_le_add_left left _) right)

-- The proposed root and conditional second tests determine a full tree.
structure Plan where
  claim : Char
  first : Test
  zero : Test
  one : Test

def lastTest (x y : Test) : Test :=
  if x ≠ A ∧ y ≠ A then A else if x ≠ B ∧ y ≠ B then B else C

def build (g : Menu) (s : Nat) : List Test → Tree
  | [] => stop
  | t :: rest =>
    if uniform s g.yes || [A,B,C].all (fun u => uniform s (get g u).ones)
    then stop
    else ask t (build g (low s (get g t)) rest) (build g (high s (get g t)) rest)

def policy (g : Menu) (p : Plan) :=
  let x := p.first
  if p.claim == 'N' then stop else
  ask x (build g (low 15 (get g x)) [p.zero, lastTest x p.zero])
        (build g (high 15 (get g x)) [p.one, lastTest x p.one])

def grade (g : Menu) (minimum : Nat) (p : Plan) :=
  let expected := if g.unknown == 0 then 'F' else if g.unknown == 15 then 'N' else 'P'
  p.claim == expected && valid g (policy g p) 15 && cost g (policy g p) 15 == minimum

end Audit
