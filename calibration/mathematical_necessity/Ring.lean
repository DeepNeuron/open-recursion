import Patterns

namespace Cave

abbrev Slot := Fin 5

def step : Slot → Key → Slot
  | x, .a => x + 1
  | x, .b => 0 - x

def run (w : Word) (x : Slot) := w.foldl step x
def flash (w : Word) := decide (run w 0 = 0)

theorem chain (u v : Word) (x : Slot) : run (u ++ v) x = run v (run u x) :=
  List.foldl_append

structure Motion where
  offset : Slot
  flip : Bool
  deriving DecidableEq, Repr

def act (m : Motion) (x : Slot) := m.offset + if m.flip then 0 - x else x
def join (l r : Motion) : Motion := ⟨act r l.offset, l.flip != r.flip⟩

theorem compose (l r : Motion) (x : Slot) :
    act (join l r) x = act r (act l x) := by
  have f : ∀ (i j x : Slot) (s t : Bool),
      act (join ⟨i,s⟩ ⟨j,t⟩) x = act ⟨j,t⟩ (act ⟨i,s⟩ x) := by decide +kernel
  exact f _ _ _ _ _

theorem ext (l r : Motion) (z : act l 0 = act r 0) (o : act l 1 = act r 1) :
    l = r := by
  have f : ∀ (i j : Slot) (s t : Bool), act ⟨i,s⟩ 0 = act ⟨j,t⟩ 0 →
      act ⟨i,s⟩ 1 = act ⟨j,t⟩ 1 → (⟨i,s⟩ : Motion) = ⟨j,t⟩ := by decide +kernel
  exact f _ _ _ _ z o

theorem assoc (l m r : Motion) : join (join l m) r = join l (join m r) := by
  apply ext <;> simp only [compose]

def atom : Key → Motion
  | .a => ⟨1,false⟩
  | .b => ⟨0,true⟩

def meaning : Word → Motion
  | [] => ⟨0,false⟩
  | x::w => join (atom x) (meaning w)

theorem represents (w : Word) (x : Slot) : act (meaning w) x = run w x := by
  induction w generalizing x with
  | nil =>
    have f : ∀ y : Slot, act (meaning []) y = run [] y := by decide +kernel
    exact f x
  | cons key w ih =>
    have f : ∀ y : Slot, act (atom .a) y = step y .a ∧ act (atom .b) y = step y .b := by
      decide +kernel
    rw [meaning, compose, ih]
    cases key
    · rw [(f x).1]; rfl
    · rw [(f x).2]; rfl

theorem concat (u v : Word) : meaning (u ++ v) = join (meaning u) (meaning v) := by
  apply ext <;> simp only [compose, represents, chain]

def turns (x : Slot) : Word := List.replicate x.val .a
def word (m : Motion) : Word := (if m.flip then [.b] else []) ++ turns m.offset

theorem onto (m : Motion) : meaning (word m) = m := by
  have f : ∀ (i : Slot) (b : Bool), meaning (word ⟨i,b⟩) = ⟨i,b⟩ := by decide +kernel
  exact f _ _

theorem home (x y : Slot) : run (turns (0 - y)) x = 0 ↔ x = y := by
  revert x y
  decide +kernel

def alike (u v : Word) := ∀ l r : Word, flash (l ++ u ++ r) = flash (l ++ v ++ r)

/-- A binary detector and both sides of a fragment suffice. -/
theorem contextual (u v : Word) : alike u v ↔ meaning u = meaning v := by
  constructor
  · intro h
    have eq (l : Word) : run u (run l 0) = run v (run l 0) := by
      have t := h l (turns (0 - (run v (run l 0))))
      simpa only [flash, chain, decide_eq_decide, home, eq_self, iff_true] using t
    apply ext
    · rw [represents, represents]; exact eq []
    · rw [represents, represents]; exact eq [.a]
  · intro h l r
    simp only [flash, ← represents, concat, h]

end Cave
