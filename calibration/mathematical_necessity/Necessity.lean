import Ring

namespace Cave

/-- Any exact way of compiling an experiment so it can be composed with
another. No assumption of associativity, minimality or finite storage. -/
structure Compiler (S : Type) where
  encode : Word → S
  combine : S → S → S
  read : S → Bool
  append : ∀ u v, encode (u ++ v) = combine (encode u) (encode v)
  exactRead : ∀ w, read (encode w) = flash w

def concrete : Compiler Motion where
  encode := meaning
  combine := join
  read m := decide (act m 0 = 0)
  append := concat
  exactRead w := by simp only [represents, flash]

variable {S : Type} (c : Compiler S)

theorem forced {u v : Word} (e : c.encode u = c.encode v) : meaning u = meaning v := by
  apply (contextual u v).mp
  intro l r
  rw [← c.exactRead, ← c.exactRead, c.append, c.append l u, e, ← c.append, ← c.append]

/-- Each possible motion needs a distinct reachable code. -/
theorem lower (i j : Motion) (h : c.encode (word i) = c.encode (word j)) : i = j := by
  simpa only [onto] using forced c h

/-- On reachable codes every correct composition projects onto the same
operation. The projection is unconstrained outside the image. -/
theorem quotient :
    ∃ q : S → Motion, (∀ w, q (c.encode w) = meaning w) ∧
      (∀ m, ∃ w, q (c.encode w) = m) ∧
      ∀ u v, q (c.combine (c.encode u) (c.encode v)) =
        join (q (c.encode u)) (q (c.encode v)) := by
  classical
  let q (s : S) := if h : ∃ w, c.encode w = s then meaning (Classical.choose h)
                    else meaning []
  have project (w : Word) : q (c.encode w) = meaning w := by
    have h : ∃ u, c.encode u = c.encode w := ⟨w, rfl⟩
    simp only [q, dif_pos h]
    exact forced c (Classical.choose_spec h)
  refine ⟨q, project, fun m => ⟨word m, by rw [project, onto]⟩, ?_⟩
  intro u v
  rw [← c.append, project, project, project, concat]

theorem order_matters :
    c.combine (c.encode [.a]) (c.encode [.b]) ≠
      c.combine (c.encode [.b]) (c.encode [.a]) := by
  rw [← c.append, ← c.append]
  intro h
  exact (by decide +kernel : meaning ([.a] ++ [.b]) ≠ meaning ([.b] ++ [.a])) (forced c h)

/-- The data may include counts of *every* scattered pattern up to k.
Even arbitrary postprocessing of those counts cannot read the detector. -/
def twins : Nat → Word × Word
  | 0 => ([.b], [.a, .b])
  | k+1 =>
    let (u,v) := twins k
    (u ++ v ++ [.b], v ++ u ++ [.b])

theorem twins_same (k : Nat) : same k (twins k).1 (twins k).2 := by
  induction k with
  | zero =>
    intro p hp
    have e : p = [] := List.length_eq_zero_iff.mp (by omega)
    simp [e, count]
  | succ k ih => exact suffix (swap ih) [.b]

abbrev opposite (m n : Motion) := m.flip = true ∧ n.flip = true ∧ m.offset ≠ n.offset

theorem distinct (k : Nat) : opposite (meaning (twins k).1) (meaning (twins k).2) := by
  induction k with
  | zero => decide +kernel
  | succ k ih =>
    have stepOpp : ∀ (i j : Slot), i ≠ j →
        opposite (join (join ⟨i,true⟩ ⟨j,true⟩) (atom .b))
          (join (join ⟨j,true⟩ ⟨i,true⟩) (atom .b)) := by decide +kernel
    have f : meaning [.b] = atom .b := by decide +kernel
    simp only [twins, concat, f]
    have gen (m n : Motion) (h : opposite m n) :
        opposite (join (join m n) (atom .b)) (join (join n m) (atom .b)) := by
      rcases m with ⟨i,s⟩
      rcases n with ⟨j,t⟩
      simp only [opposite] at h
      rw [h.1, h.2.1]
      exact stepOpp i j h.2.2
    exact gen _ _ ih

theorem no_fixed_order (k : Nat) :
    ∃ u v, same k u v ∧ flash u ≠ flash v := by
  let u := (twins k).1
  let v := (twins k).2
  let r := turns (0 - run u 0)
  refine ⟨u ++ r, v ++ r, suffix (twins_same k) r, ?_⟩
  have ne : run u 0 ≠ run v 0 := by
    have off : ∀ (i : Slot) (s : Bool), act ⟨i,s⟩ 0 = i := by decide +kernel
    rw [← represents, ← represents, off, off]
    exact (distinct k).2.2
  simp only [flash, chain, r, ne_eq, decide_eq_decide, home, eq_self, iff_true, true_iff]
  exact Ne.symm ne

end Cave
