import Trace
import Replay

namespace TraceMemory

def series (p : Rule) (fuel : Nat) : Nat → Scene → Option (List Word × Scene)
  | 0, scene => some ([],scene)
  | k+1, scene => do
    let (out, next) ← recall p fuel scene
    let (outs, final) ← series p fuel k next
    return (out :: outs, final)

def Reusable (p : Rule) : Prop :=
  ∀ s, 0 < s → ∀ w : Word, ∀ n, w.length ≤ n → ∀ k,
    series p n k (expose p s w) = some (List.replicate k w,expose p s w)

theorem repeated (e d : Bool) : Reusable (family e d) := by
  intro s hs w n hn k
  induction k with
  | zero => rfl
  | succ k ih =>
    simp [series, forward e d s hs w n hn, ih, List.replicate_succ]

-- A fresh agent, cue, or fixed future interaction can be absorbed into read.
-- Two histories with a common accessible residual must have a common reply.
theorem necessary {H S A : Type} (save : H → S) (read : S → A) (want : H → A)
    (exactness : ∀ w, read (save w) = want w) {u v : H} (same : save u = save v) :
    want u = want v := by
  rw [← exactness, same, exactness]

-- Two demonstrators can perform identical gestures. Exposing only the
-- gestures discards their origin even in the lossless ideal machine.
theorem noOwner (p : Rule) (s : Nat) (w : Word) (who : Scene → Bool) :
    ¬ ∀ actor : Bool, who (expose p s w) = actor := by
  intro h
  have bad := (h false).symm.trans (h true)
  contradiction

-- The exact same state can suffice for one question and fail for another.
theorem orderWithoutOwner (e d : Bool) (s : Nat) (hs : 0 < s) (w : Word) :
    let p := family e d
    recall p w.length (expose p s w) = some (w, expose p s w) ∧
    ¬ ∃ who : Scene → Bool, ∀ actor : Bool, who (expose p s w) = actor := by
  exact ⟨forward e d s hs w w.length (Nat.le_refl _),
    fun ⟨who,h⟩ => noOwner _ s w who h⟩

theorem faithful (e d : Bool) (s : Nat) (hs : 0 < s) (u v : Word)
    (same : expose (family e d) s u = expose (family e d) s v) : u = v := by
  let n := u.length + v.length
  have a := forward e d s hs u n (by unfold n; omega)
  have b := forward e d s hs v n (by unfold n; omega)
  dsimp only at a b
  rw [same,b] at a
  exact (congrArg Prod.fst (Option.some.inj a)).symm

-- In one pass the source never receives a pulse back. Once it stops
-- it cannot speak again on the same route, even with a larger fuel budget.
theorem quiet (p : Rule) (n : Nat) (a b : Dev) (out : Word) (z : Scene)
    (h : pass p n a b = some (out,z)) : contact p z.1 = none := by
  induction n generalizing a b out with
  | zero =>
    cases eq : contact p a <;> simp [pass,eq] at h
    obtain ⟨rfl,rfl⟩ := h
    exact eq
  | succ n ih =>
    rw [pass] at h
    cases eq : contact p a with
    | none =>
      simp only [eq,Option.some.injEq,Prod.mk.injEq] at h
      obtain ⟨rfl,rfl⟩ := h
      exact eq
    | some cmd =>
      obtain ⟨bit,c⟩ := cmd
      simp only [eq] at h
      cases r : pass p n c (push p b bit) with
      | none => simp [r] at h
      | some t =>
        obtain ⟨xs,sc⟩ := t
        simp [r] at h
        obtain ⟨_,rfl⟩ := h
        exact ih _ _ _ r

theorem oneWay (p : Rule) (a b : Dev) (n m : Nat) (out : Word) (z : Scene)
    (h : pass p n a b = some (out,z)) :
    pass p m z.1 z.2 = some ([],z) := by
  have q := quiet p n a b out z h
  cases m <;> simp [pass,q]

-- One replay per outer mark. The trace length realizes the same pulse
-- count as the frozen 009 controller with a built-in rewind.
theorem bridge (p : Rule) (hp : Reusable p) (s : Nat) (hs : 0 < s)
    (w : Word) (n : Nat) (hn : w.length ≤ n) (k : Nat) :
    ∃ rows, series p n k (expose p s w) = some (rows, expose p s w) ∧
      Necessity.Emits Necessity.afterRow k w.length ⟨1,k,w.length⟩ rows.flatten.length := by
  refine ⟨List.replicate k w, hp s hs w n hn k, ?_⟩
  have length : (List.replicate k w).flatten.length = k*w.length := by
    induction k with
    | zero => simp
    | succ k ih =>
      rw [List.replicate_succ, List.flatten_cons, List.length_append, ih, Nat.succ_mul,
          Nat.add_comm]
  rw [length]
  exact Necessity.afterLaw k w.length

end TraceMemory
