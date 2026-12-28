import Std

/- All four bounds use the same interface. Each pack consumes three constraints.
   The arithmetic equality is a separate auxiliary lemma. -/
namespace OrbitCover

inductive V where
  | a | b | c | d | e | f
  deriving DecidableEq, Repr
open V

def total (w : V → Nat) := w a + w b + w c + w d + w e + w f

theorem pack {x y z : Nat} (hx : x ≤ 2) (hy : y ≤ 2) (hz : z ≤ 2) :
    x + y + z ≤ 6 :=
  Nat.add_le_add (Nat.add_le_add hx hy) hz

theorem finish (w : V → Nat) {x y z : Nat} (hx : x ≤ 6) (hy : y ≤ 6) (hz : z ≤ 6)
    (balance : x + y + z = total w + total w + total w) : total w ≤ 6 := by
  omega

variable (w : V → Nat) (h : ∀ u v : V, u ≠ v → w u + w v ≤ 2)
include h

theorem alder : total w ≤ 6 := by
  exact finish w
    (pack (h a b (by decide)) (h c d (by decide)) (h e f (by decide)))
    (pack (h a c (by decide)) (h b e (by decide)) (h d f (by decide)))
    (pack (h a f (by decide)) (h b d (by decide)) (h c e (by decide)))
    (by as_aux_lemma => unfold total; ac_rfl)

theorem birch : total w ≤ 6 := by
  exact finish w
    (pack (h a b (by decide)) (h c d (by decide)) (h e f (by decide)))
    (pack (h a c (by decide)) (h b e (by decide)) (h d f (by decide)))
    (pack (h a d (by decide)) (h b f (by decide)) (h c e (by decide)))
    (by as_aux_lemma => unfold total; ac_rfl)

theorem maple : total w ≤ 6 := by
  have t0 := pack (h e f (by decide)) (h a b (by decide)) (h c d (by decide))
  have t1 := pack (h c e (by decide)) (h a d (by decide)) (h b f (by decide))
  have t2 := pack (h b e (by decide)) (h d f (by decide)) (h a c (by decide))
  exact finish w t0 t1 t2
    (by as_aux_lemma => unfold total; ac_rfl)

theorem willow : total w ≤ 6 := by
  have t0 := pack (h e f (by decide)) (h a b (by decide)) (h c d (by decide))
  have t1 := pack (h c e (by decide)) (h a f (by decide)) (h b d (by decide))
  have t2 := pack (h b e (by decide)) (h d f (by decide)) (h a c (by decide))
  exact finish w t0 t1 t2
    (by as_aux_lemma => unfold total; ac_rfl)

end OrbitCover
