import Std

namespace Probes

inductive Q where
  | a | b | ab | c | ac | bc
  deriving DecidableEq, Repr
open Q
abbrev Law := Q → Bool

-- Empty never works. Full always works. These are the six remaining bits.
def good (f : Law) : Bool :=
  (!(f a) || (f ab && f ac)) && (!(f b) || (f ab && f bc)) &&
  (!(f c) || (f ac && f bc))

def pair : Law
  | ab | ac | bc => true
  | _ => false

def flip (q : Q) (r : Q) : Bool :=
  if q = r then !(pair r) else pair r

theorem neighbors (q : Q) : good pair = true ∧ good (flip q) = true := by
  cases q <;> decide

-- none denotes the full bundle. A singleton that works is always optimal.
def optimal (f : Law) : Option Q → Bool
  | none => !(f a || f b || f c || f ab || f ac || f bc)
  | some q => f q && (!(pair q) || !(f a || f b || f c))

inductive Tree (T : Type) where
  | leaf (x : T)
  | ask (q : Q) (off on : Tree T)

open Tree
variable {T : Type}

def result (f : Law) : Tree T → T
  | leaf x => x
  | ask q l r => if f q then result f r else result f l

def path (f : Law) : Tree T → List Q
  | leaf _ => []
  | ask q l r => q :: (if f q then path f r else path f l)

def depth : Tree T → Nat
  | leaf _ => 0
  | ask _ l r => 1 + max (depth l) (depth r)

theorem bound (f : Law) (t : Tree T) : (path f t).length ≤ depth t := by
  induction t with
  | leaf => exact Nat.le_refl 0
  | ask q l r ihl ihr =>
    cases h : f q <;> simp [path, depth, h] <;> omega

theorem unchanged (q : Q) (t : Tree T) (miss : q ∉ path pair t) :
    result (flip q) t = result pair t := by
  induction t with
  | leaf => rfl
  | ask r l s ihl ihs =>
    have ne : q ≠ r := by intro e; apply miss; simp [path, e]
    have e : flip q r = pair r := by simp [flip, ne]
    cases h : pair r <;> simp [path, h] at miss <;> simp [result, e, h]
    · exact ihl miss.2
    · exact ihs miss.2

theorem required (t : Tree Law) (ok : ∀ f, good f = true → result f t = f)
    (q : Q) : q ∈ path pair t := by
  apply Classical.byContradiction; intro h
  have eq := unchanged q t h
  rw [ok _ (neighbors q).2, ok _ (neighbors q).1] at eq
  have bad := congrFun eq q
  simp [flip] at bad

def visits (l : List Q) (q : Q) := if q ∈ l then 1 else 0

theorem visitBound (l : List Q) :
    visits l a + visits l b + visits l c + visits l ab +
    visits l ac + visits l bc ≤ l.length := by
  induction l with
  | nil => decide
  | cons q l ih =>
    cases q <;> simp only [visits, List.mem_cons, List.length_cons] at * <;>
      simp at * <;> omega

-- Flipping each of six separate rows at the two-of-three law still
-- gives a valid law. The path on that one law must visit all six rows.
theorem mapLower (t : Tree Law) (ok : ∀ f, good f = true → result f t = f) :
    6 ≤ depth t := by
  have h := Nat.le_trans (visitBound (path pair t)) (bound pair t)
  simpa [visits, required t ok] using h

-- The chosen pair and all three singleton queries are indispensable.
theorem actionLower (t : Tree (Option Q))
    (ok : ∀ f, good f = true → optimal f (result f t) = true) :
    4 ≤ depth t := by
  have hp := ok pair (by decide)
  have must (q : Q) (bad : optimal (flip q) (result pair t) = false) :
      q ∈ path pair t := by
    apply Classical.byContradiction; intro miss
    have h := ok (flip q) (neighbors q).2
    rw [unchanged q t miss, bad] at h
    contradiction
  have h := Nat.le_trans (visitBound (path pair t)) (bound pair t)
  cases e : result pair t with
  | none => rw [e] at hp; contradiction
  | some q =>
    rw [e] at hp
    rw [e] at must
    cases q <;> first | contradiction | skip
    all_goals
      have ha := must a (by decide)
      have hb := must b (by decide)
      have hc := must c (by decide)
      first
      | have hd := must ab (by decide)
      | have hd := must ac (by decide)
      | have hd := must bc (by decide)
      simp only [visits, ha, hb, hc, hd, if_true] at h
      omega

def take (q : Q) : Tree (Option Q) := leaf (some q)
def policy : Tree (Option Q) :=
  ask a
    (ask ab
      (ask ac (ask bc (leaf none) (take bc)) (ask c (take ac) (take c)))
      (ask b (ask c (take ab) (take c)) (take b)))
    (take a)

theorem actionUpper (f : Law) (valid : good f = true) :
    depth policy = 4 ∧ optimal f (result f policy) = true := by
  constructor
  · decide
  · unfold policy take
    cases ha : f a <;> cases hb : f b <;> cases hc : f c <;>
      cases hd : f ab <;> cases he : f ac <;> cases hf : f bc <;>
      simp [good, result, ha, hb, hc, hd, he, hf, optimal, pair] at *

-- Six direct answers reconstruct the whole law. This upper bound has no
-- monotonicity assumption. The lower bound even allows adaptive branching.
def readAll (f : Law) : Law
  | a => f a
  | b => f b
  | c => f c
  | ab => f ab
  | ac => f ac
  | bc => f bc

theorem readAllExact (f : Law) : readAll f = f := by
  funext q
  cases q <;> rfl

-- For a fixed panel, every omitted row hides an action-changing pair.
-- Take the upward closure of the omitted bundle with and without that row.
def strictSuperset (q r : Q) : Bool :=
  match q, r with
  | a, ab | a, ac | b, ab | b, bc | c, ac | c, bc => true
  | _, _ => false

def closure (q r : Q) := decide (q = r) || strictSuperset q r

theorem omission (q : Q) :
    good (closure q) = true ∧ good (strictSuperset q) = true ∧
    (∀ r, r ≠ q → closure q r = strictSuperset q r) ∧
    (∀ choice, optimal (closure q) choice = true →
               optimal (strictSuperset q) choice = false) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · cases q <;> decide
  · cases q <;> decide
  · intro r h
    simp [closure, Ne.symm h]
  · intro choice
    cases choice with
    | none => cases q <;> decide
    | some r => cases q <;> cases r <;> decide

#print axioms readAllExact
#print axioms omission
#print axioms neighbors
#print axioms bound
#print axioms unchanged
#print axioms required
#print axioms visitBound
#print axioms mapLower
#print axioms actionLower
#print axioms actionUpper

end Probes
