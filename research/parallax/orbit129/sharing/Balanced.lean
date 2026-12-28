import Std

namespace OrbitSharing

/-- Four ordered uses. True denotes the second definition. -/
abbrev Row := Bool × Bool × Bool × Bool

def balanced (r : Row) : Bool :=
  [r.1, r.2.1, r.2.2.1, r.2.2.2].count true == 2

def flip (r : Row) : Row := (!r.1, !r.2.1, !r.2.2.1, !r.2.2.2)

/-- Which of positions 2, 3, 4 repeats the first producer? -/
def partner (r : Row) : Bool × Bool :=
  (r.1 == r.2.1, r.1 == r.2.2.1)

def restore (b : Bool) (code : Bool × Bool) : Row :=
  (b, if code.1 then b else !b, if code.2 then b else !b,
   if code.1 || code.2 then !b else b)

theorem twoBits : ∀ r : Row, balanced r → restore r.1 (partner r) = r := by
  rintro ⟨a,b,c,d⟩
  revert a b c d
  decide

set_option maxRecDepth 4096 in
set_option maxHeartbeats 1200000 in
theorem freeClasses : ∀ r s : Row, balanced r → balanced s →
    (partner r = partner s ↔ r = s ∨ flip r = s) := by
  rintro ⟨a,b,c,d⟩ ⟨e,f,g,h⟩
  revert a b c d e f g h
  decide

/-- Even allowing an arbitrary encoder, one bit must collide within
    either fixed-first group, including modulo the two possible renamings. -/
theorem oneBitFails (encode : Row → Bool) (b : Bool) :
    ∃ r s : Row, balanced r ∧ balanced s ∧ r.1 = b ∧ s.1 = b ∧
      encode r = encode s ∧ r ≠ s ∧ flip r ≠ s := by
  let x : Row := (b, b, !b, !b)
  let y : Row := (b, !b, b, !b)
  let z : Row := (b, !b, !b, b)
  have pigeon : ∀ a c d : Bool, a = c ∨ a = d ∨ c = d := by decide
  rcases pigeon (encode x) (encode y) (encode z) with h | h | h
  · refine ⟨x, y, ?_, ?_, rfl, rfl, h, ?_, ?_⟩ <;> cases b <;> decide
  · refine ⟨x, z, ?_, ?_, rfl, rfl, h, ?_, ?_⟩ <;> cases b <;> decide
  · refine ⟨y, z, ?_, ?_, rfl, rfl, h, ?_, ?_⟩ <;> cases b <;> decide

end OrbitSharing
