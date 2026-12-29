import Std

namespace Provenance

structure Square where
  a : Bool
  b : Bool
  c : Bool
  d : Bool
  deriving DecidableEq, Repr

def edges (x : Square) : Square :=
  ⟨x.a != x.b, x.c != x.d, x.a != x.c, x.b != x.d⟩

def negate (x : Square) : Square := ⟨!x.a,!x.b,!x.c,!x.d⟩

/-- Changing one coordinate at a time gives two routes across the square.
    Scalar endpoint differences telescope. They cannot witness holonomy. -/
theorem flat (x : Square) :
    ((edges x).a != (edges x).d) = ((edges x).c != (edges x).b) := by
  obtain ⟨a,b,c,d⟩ := x
  cases a <;> cases b <;> cases c <;> cases d <;> decide

def restore (seed : Bool) (e : Square) : Square :=
  ⟨seed, seed != e.a, seed != e.c, (seed != e.c) != e.b⟩

theorem invert (x : Square) :
    restore x.a (edges x) = x ∧ restore (!x.a) (edges x) = negate x := by
  obtain ⟨a,b,c,d⟩ := x
  cases a <;> cases b <;> cases c <;> cases d <;> decide

/-- What can be identified from the four edge features exactly. -/
theorem equivalence (x y : Square) :
    edges x = edges y ↔ y = x ∨ y = negate x := by
  constructor
  · intro h
    have eq := (invert y).1.symm
    rw [← h] at eq
    have split : y.a = x.a ∨ y.a = !x.a := by
      cases hx : x.a <;> cases hy : y.a <;> decide
    rcases split with same | diff
    · rw [same] at eq
      exact Or.inl (eq.trans (invert x).1)
    · rw [diff] at eq
      exact Or.inr (eq.trans (invert x).2)
  · rintro (rfl | rfl)
    · rfl
    · obtain ⟨a,b,c,d⟩ := x
      cases a <;> cases b <;> cases c <;> cases d <;> decide

/-- Equal accuracy need not imply equal response geometry. The correct
    assignment-major vector is false, true, true, false. -/
def hits (x : Square) :=
  (!x.a).toNat + x.b.toNat + x.c.toNat + (!x.d).toNat

example : ∃ x y, hits x = hits y ∧ edges x ≠ edges y := by
  exact ⟨⟨false,false,false,false⟩,⟨false,false,true,true⟩,by decide⟩

/-- Identical transmitted records cannot distinguish original histories
    under a fixed reader, even with arbitrary downstream processing. -/
theorem bottleneck {History Record Observation Label : Type}
    (write : History → Record) (read : Record → Observation)
    (decode : Observation → Label) (a b : History) (same : write a = write b) :
    decode (read (write a)) = decode (read (write b)) := by
  rw [same]

/-- One observation cannot support two different correct history labels. -/
theorem collision {History Observation : Type}
    (observe : History → Observation) (decode : Observation → History)
    (a b : History) (distinct : a ≠ b) (same : observe a = observe b) :
    ¬ (decode (observe a) = a ∧ decode (observe b) = b) := by
  rintro ⟨ha,hb⟩
  exact distinct (ha.symm.trans ((congrArg decode same).trans hb))

/-- For a fixed role and topic, even a decoder given the whole support
    of observations can identify at most one history per distinct trace.
    Apply to the list of correctly decoded histories and the distinct edges. -/
theorem ceiling {H O : Type} [DecidableEq O] (obs : H → O) (decode : O → H)
    (success : List H) (support : List O) (nd : success.Nodup)
    (correct : ∀ h ∈ success, obs h ∈ support ∧ decode (obs h) = h) :
    success.length ≤ support.length := by
  induction success generalizing support with
  | nil => simp
  | cons h rest ih =>
    obtain ⟨absent, uniq⟩ := List.nodup_cons.mp nd
    obtain ⟨mem, ok⟩ := correct h (by simp)
    have smaller : rest.length ≤ (support.erase (obs h)).length := by
      apply ih _ uniq
      intro k hk
      obtain ⟨inside, valid⟩ := correct k (by simp [hk])
      have diff : obs k ≠ obs h := by
        intro equal
        have same := valid.symm.trans ((congrArg decode equal).trans ok)
        exact absent (same ▸ hk)
      exact ⟨(List.mem_erase_of_ne diff).mpr inside, valid⟩
    rw [List.length_erase_of_mem mem] at smaller
    have pos := List.length_pos_of_mem mem
    rw [List.length_cons]
    omega

end Provenance
