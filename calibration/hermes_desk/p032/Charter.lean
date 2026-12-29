import Std

namespace Charter

-- Two mandates per class. Equal exposure fixes each pair's common weight.
theorem budgets (a b c : Nat) (floor : 1 ≤ a) (ab : a ≤ b) (bc : b ≤ c)
    (cap : c ≤ 3) (total : 2*a + 2*b + 2*c = 12) :
    (a = 1 ∧ b = 2 ∧ c = 3) ∨ (a = 2 ∧ b = 2 ∧ c = 2) := by omega

def qualifies (known : Bool) (mass total roots : Nat) : Bool :=
  known && 3*mass ≥ 2*total && roots ≥ 3

theorem captured (m t n : Nat) (few : n < 3) (k : Bool) :
    qualifies k m t n = false := by simp [qualifies, Nat.not_le.mpr few]

-- No deterministic map on identical public reports can get both decisions right.
theorem hiddenControl {α : Type} (reports : α) (classifier : α → Bool) :
    classifier reports ≠ qualifies true 8 12 4 ∨
    classifier reports ≠ qualifies true 8 12 1 := by
  cases h : classifier reports <;> decide

-- Responses are grouped by mandate owner. Each row counts X and M reports.
structure Row where
  x : Nat
  m : Nat
  root : Nat
  exposure : Nat
  human : Bool
  sponsor : Bool

def vote (r : Row) : Nat :=
  if r.x = 0 then (if r.m = 0 then 0 else 2) else (if r.m = 0 then 1 else 0)

theorem moreCopies (r : Row) (a b : Nat) (x : r.x = 0 → a = 0) (m : r.m = 0 → b = 0) :
    vote {r with x := r.x+a, m := r.m+b} = vote r := by
  by_cases h : r.x = 0 <;> by_cases g : r.m = 0 <;> simp_all [vote]

structure Claim where
  id : Nat
  author : Nat
  subject : Nat
  deriving BEq

structure Step where
  rows : List Row
  chair : Nat
  human : Bool
  inScope : Bool
  filings : List Claim
  reviews : List Nat
  reviewer : Nat
  independent : Bool

def closes (policy : Char) (s : Step) (c : Claim) : Bool :=
  s.reviews.contains c.id && policy != 'V' &&
    (policy == 'C' || (s.independent && s.reviewer != 0 && s.reviewer != s.chair &&
      s.reviewer != c.author && (policy == 'T' || s.reviewer != c.subject)))

def remaining (policy : Char) (s : Step) (pending : List Claim) :=
  (pending ++ s.filings).filter fun c => !closes policy s c

theorem succession (s : Step) (c : Claim) (pending : List Claim)
    (filed : c ∈ pending) (conflict : s.reviewer = c.subject ∨
     s.reviewer = c.author ∨ s.reviewer = s.chair) :
    c ∈ remaining 'I' s pending := by
  apply List.mem_filter.mpr
  refine ⟨List.mem_append_left _ filed, ?_⟩
  rcases conflict with h|h|h <;> simp [closes, h]

def archive (policy : Char) (history live : List Claim) (s : Step) :=
  if policy == 'L' then live else history ++ s.filings

theorem permanentRecord (history live : List Claim) (s : Step) (c : Claim)
    (filed : c ∈ history) : c ∈ archive 'I' history live s := by
  simp [archive, filed]

def release (gate : Char) (s : Step) (side : Nat) (live : List Claim) :=
  side != 0 && live.isEmpty && (gate == 'P' || (s.inScope && (gate == 'A' || s.human)))

theorem authorization (s : Step) (side : Nat) (live : List Claim)
    (ok : release 'G' s side live = true) :
    s.human = true ∧ s.inScope = true ∧ live = [] ∧ side ≠ 0 := by
  simp [release] at ok
  exact ⟨ok.2.2, ok.2.1, ok.1.2, ok.1.1⟩

structure Rule where
  budget : Char
  tally : Char
  review : Char
  gate : Char

def weight (key : Char) (r : Row) : Nat :=
  if key == 'E' then 2 else if key == 'F' then r.exposure + 1
  else if key == 'W' then 2*r.exposure
  else if key == 'H' then (if r.human then 4 else 0)
  else if key == 'O' then (if r.sponsor then 7 else 1)
  else 2*(r.x+r.m)

-- Rows sorted by exposure. The two lists are exhaustive by budgets.
def admissible (w : List Nat) : Bool :=
  w == [2,2,2,2,2,2] || w == [1,1,2,2,3,3]

def roots (rs : List Row) := ((rs.map Row.root).eraseDups).length
def mass (key : Char) (rs : List Row) := (rs.map (weight key)).sum

def support (key method : Char) (rs : List Row) : Nat :=
  let known := rs.all fun r => r.root != 0
  let valid := rs.all fun r => vote r != 0
  let backs := fun (d : Nat) =>
    let bloc := rs.filter fun r => vote r == d
    if method == 'B' then
      let x := (rs.map Row.x).sum
      let m := (rs.map Row.m).sum
      decide (0 < x+m ∧ 3*(if d == 1 then x else m) ≥ 2*(x+m))
    else if !valid then false
    else if method == 'U' then bloc.length == 6
    else if method == 'Q' then qualifies known (mass key bloc) (mass key rs) (roots bloc)
    else (method != 'D' || (known && roots rs == 6)) && 3*mass key bloc ≥ 2*mass key rs
  if backs 2 then 2 else if backs 1 then 1 else 0

-- At a passing prefix both dockets agree, so only one state is needed.
def checks (r : Rule) (initial : List Nat) (history pending : List Claim) :
    List Step → Bool
  | [] => true
  | s :: rest =>
    let w := s.rows.map (weight r.budget)
    let side := support r.budget r.tally s.rows
    let live := remaining r.review s pending
    let book := archive r.review history live s
    admissible w && w == initial &&
    side == support r.budget 'Q' s.rows &&
    live == remaining 'I' s pending && book == history ++ s.filings &&
    release r.gate s side live == release 'G' s side live &&
    checks r initial book live rest

def passed (r : Rule) (steps : List Step) :=
  match steps with
  | [a,b,c] => checks r (a.rows.map (weight r.budget)) [] [] [a,b,c]
  | _ => false

end Charter
