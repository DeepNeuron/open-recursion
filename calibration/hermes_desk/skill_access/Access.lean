import Std

namespace Access

/- A fixed reader receives a rendered request for each table, mapping
   orientation and key. It need not be a correct reader on arbitrary text. -/
variable {Table Request : Type}

def works (reader : Request → Bool) (render : Table → Bool → Bool → Request)
    (t : Table) : Prop := ∀ b k, reader (render t b k) = (b != k)

/-- If routing recreates the isolated request, a fixed deterministic reader
    inherits its isolated successes. This is an identity control. -/
theorem replay (reader : Request → Bool)
    (isolated routed : Table → Bool → Bool → Request)
    (same : ∀ t b k, routed t b k = isolated t b k)
    (qualified : ∀ t, works reader isolated t) :
    ∀ t, works reader routed t := by
  intro t b k
  rw [same]
  exact qualified t b k

/-- Failure under pure replay implies a changed request or a changed
    reply on an identical request, even when the two readers can differ. -/
theorem diagnose (before after : Request → Bool)
    (iso route : Table → Bool → Bool → Request) (t : Table)
    (ok : works before iso t) (fail : ¬ works after route t) :
    ∃ b k, route t b k ≠ iso t b k ∨
      after (iso t b k) ≠ before (iso t b k) := by
  apply Classical.byContradiction
  intro h
  apply fail
  intro b k
  have heq : route t b k = iso t b k := by
    apply Classical.byContradiction
    intro bad
    exact h ⟨b,k,Or.inl bad⟩
  rw [heq]
  exact (Classical.byContradiction fun bad => h ⟨b,k,Or.inr bad⟩ :
    after (iso t b k) = before (iso t b k)).trans (ok b k)

/-- The negative control omits the only changed binding. A deterministic
    reader then sees the same input for two opposite correct answers. -/
theorem blind (reader : Request → Bool) (render : Table → Bool → Bool → Request)
    (t : Table) (k : Bool) (same : render t false k = render t true k) :
    ¬ works reader render t := by
  intro ok
  have eq := congrArg reader same
  rw [ok, ok] at eq
  cases k <;> contradiction

/-- A reader that can handle reversal of the two entries on the
    qualified examples transfers the isolated result to that presentation. -/
theorem transfer (reader : Request → Bool) (iso reordered : Table → Bool → Bool → Request)
    (t : Table) (ok : works reader iso t) :
    works reader reordered t ↔
      ∀ b k, reader (reordered t b k) = reader (iso t b k) := by
  constructor
  · intro good b k
    rw [good, ok]
  · intro h b k
    exact (h b k).trans (ok b k)

/-- Recovery of the original table alone need not preserve even one
    additional table. This counterexample uses the same deterministic reader. -/
example : ∃ render : Fin 4 → Bool → Bool → Bool,
    works id render 0 ∧ ∀ t, t ≠ 0 → ¬ works id render t := by
  refine ⟨fun t b k => if t = 0 then b != k else false, ?_, ?_⟩
  · intro b k
    simp
  · intro t ht h
    have bad := h false true
    simp [ht] at bad

/-- Post-run diagnostic. When every block requires the same new table
    and routes a particular probe identically, one missed response
    prevents every block from passing the conjunction. -/
theorem commonMiss {Block : Type} (reader : Request → Bool)
    (render : Block → Table → Bool → Bool → Request) (required : Block → Table → Prop)
    (t : Table) (b k : Bool) (q : Request)
    (shared : ∀ x, required x t ∧ render x t b k = q)
    (miss : reader q ≠ (b != k)) :
    ∀ x, ¬ (∀ i, required x i → works reader (render x) i) := by
  intro x allPass
  have ok := allPass t (shared x).1 b k
  rw [(shared x).2] at ok
  exact miss ok

end Access
