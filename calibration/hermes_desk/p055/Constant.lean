
namespace Lexical

-- A post-run implication of balanced four-cell targets. All four responses
-- must be valid. The two rows are facts, the two columns are terms.
structure Square where
  a : Bool
  b : Bool
  c : Bool
  d : Bool
  key : Bool

def Square.hits (s : Square) : Nat :=
  (s.a == s.key).toNat + (s.b == !s.key).toNat +
  (s.c == !s.key).toNat + (s.d == s.key).toNat

def Square.pairs (s : Square) : Nat :=
  (s.a == s.key && s.b == !s.key).toNat +
  (s.c == !s.key && s.d == s.key).toNat +
  (s.a == s.key && s.c == !s.key).toNat +
  (s.b == !s.key && s.d == s.key).toNat

def Square.constant (s : Square) := s.a == s.b && s.a == s.c && s.a == s.d

theorem localBound (s : Square) (h : s.pairs = 0) :
    s.hits ≤ 2 ∧ (s.hits = 2 → s.constant = true) := by
  obtain ⟨a,b,c,d,k⟩ := s
  cases a <;> cases b <;> cases c <;> cases d <;> cases k <;>
    simp [Square.pairs, Square.hits, Square.constant] at *

def hitsTotal (xs : List Square) := (xs.map Square.hits).sum
def pairTotal (xs : List Square) := (xs.map Square.pairs).sum

theorem saturation (xs : List Square) (h : pairTotal xs = 0) :
    hitsTotal xs ≤ 2 * xs.length ∧
    (hitsTotal xs = 2 * xs.length → xs.all Square.constant = true) := by
  induction xs with
  | nil => simp [hitsTotal]
  | cons s rest ih =>
    have hp : s.pairs + pairTotal rest = 0 := by simpa [pairTotal] using h
    have hh : hitsTotal (s :: rest) = s.hits + hitsTotal rest := by simp [hitsTotal]
    obtain ⟨lh,lc⟩ := localBound s (by omega)
    obtain ⟨rh,rc⟩ := ih (by omega)
    rw [hh,List.length_cons]
    constructor
    · omega
    · intro eq
      simp [lc (by omega),rc (by omega)]

-- For a collection of constant tables, each Yes table contributes four
-- Yes replies. No individual role or object need be reconstructed.
def yesTotal (xs : List Square) :=
  (xs.map fun s => s.a.toNat + s.b.toNat + s.c.toNat + s.d.toNat).sum

theorem yesCount (xs : List Square) (h : xs.all Square.constant = true) :
    yesTotal xs = 4 * xs.countP (fun s => s.a) := by
  induction xs with
  | nil => simp [yesTotal]
  | cons s rest ih =>
    simp only [List.all_cons, Bool.and_eq_true] at h
    have t : s.a = s.b ∧ s.a = s.c ∧ s.a = s.d := by
      simpa [Square.constant, and_assoc] using h.1
    have splitYes : yesTotal (s::rest) =
        s.a.toNat + s.b.toNat + s.c.toNat + s.d.toNat + yesTotal rest := by simp [yesTotal]
    rw [splitYes, ih h.2, ← t.1, ← t.2.1, ← t.2.2]
    cases ha : s.a <;> simp [List.countP_cons, ha] <;> omega

end Lexical
