import Worlds
namespace Freedom
open Key

-- The new operation may even be implemented differently on the two sides.
def Compatible (c d : Control) :=
  ∀ x y, view x = view y → view (c x) = view (d y)

def Six (c d : Control) :=
  ∀ w : Word, w.length ≤ 6 → read (sys orbit c) w = read (sys echo d) w

theorem closed_of_compatible {c d : Control} (h : Compatible c d) :
    Closed (sys orbit c) (sys echo d) (fun x y => view x = view y) := by
  intro x y e
  refine ⟨congrArg (fun p : View => p.1) e,?_⟩
  intro k
  cases k
  · exact (commute x).1.trans (by rw [e]; exact (commute y).2.1.symm)
  · exact (commute x).2.2.trans (by rw [e]; exact (commute y).2.2.symm)
  · exact h x y e
  · rfl

theorem unbounded_policy {c d : Control} (h : Compatible c d)
    {P : Type} (policy : P → Bool → Key × P) (depth : Nat) (p : P) :
    trace (sys orbit c) policy p home depth = trace (sys echo d) policy p home depth :=
  adaptive _ _ (closed_of_compatible h) policy depth p home home rfl

theorem old_policy {P : Type} (policy : P → Bool → Key × P) (depth : Nat) (p : P) :
    trace (sys orbit id) policy p home depth = trace (sys echo id) policy p home depth :=
  unbounded_policy (fun _ _ e => e) policy depth p

-- A calibrated control never appears in a preparation prefix here.
-- For each macrostate reach two different representatives in opposite machines.
def apart : View → Word
  | (false,false) => [B,A,A]
  | (false,true) => [B,A,A,A]
  | (true,false) => [B,A,B,A]
  | (true,true) => [A,B,A,A]

theorem cross (c d : Control) (x : Cell) :
    let u := apart (view x)
    let l := atWord (sys orbit c) u
    let r := atWord (sys echo d) u
    u.length ≤ 4 ∧ ((l = x ∧ r = twin x) ∨ (l = twin x ∧ r = x)) := by
  rcases x with ⟨l,r,s⟩
  cases l <;> cases r <;> cases s <;>
    refine ⟨by decide,?_⟩ <;> first | exact Or.inl ⟨rfl,rfl⟩ | exact Or.inr ⟨rfl,rfl⟩

-- The 12 prefixes each need a lamp reading after C and another after C,A.
def Test (c d : Control) (w : Word) :=
  read (sys orbit c) (w ++ [C]) = read (sys echo d) (w ++ [C]) ∧
  read (sys orbit c) ((w ++ [C]) ++ [A]) = read (sys echo d) ((w ++ [C]) ++ [A])
def Panel (c d : Control) :=
  (∀ x, Test c d (address x)) ∧ (∀ q, Test c d (apart q))

theorem two_readings {c d : Control} {w : Word} (e : Test c d w) :
    view (c (atWord (sys orbit c) w)) = view (d (atWord (sys echo d) w)) := by
  unfold Test read at e
  simp only [next] at e
  exact Prod.ext e.1 e.2

theorem sufficient {c d : Control} (p : Panel c d) : Compatible c d := by
  have diag (x : Cell) : view (c x) = view (d x) := by
    have e := two_readings (p.1 x)
    rwa [(access c d x).1,(access c d x).2.1] at e
  intro x y eq
  rcases (paired x y).mp eq with rfl|rfl
  · exact diag _
  · have e := two_readings (p.2 (view x))
    rcases (cross c d x).2 with ⟨l,r⟩|⟨l,r⟩
    · rwa [l,r] at e
    · rw [l,r] at e
      exact (diag x).trans (e.symm.trans (diag (twin x)))

theorem six_panel {c d : Control} (h : Six c d) : Panel c d := by
  have part (u : Word) (hu : u.length ≤ 4) : Test c d u := by
    exact ⟨h _ (by simp; omega), h _ (by simp; omega)⟩
  constructor
  · intro x; exact part _ (access c d x).2.2
  · rintro ⟨a,b⟩
    apply part
    cases a <;> cases b <;> decide

theorem boundary (c d : Control) :
    Agree (sys orbit c) (sys echo d) ↔ Compatible c d := by
  constructor
  · intro e; exact sufficient (six_panel (fun w _ => e w))
  · intro h; exact all_words _ _ (closed_of_compatible h) rfl

theorem six_complete (c d : Control) : Six c d ↔ Agree (sys orbit c) (sys echo d) :=
  ⟨fun s => (boundary _ _).mpr (sufficient (six_panel s)),fun h w _ => h w⟩

theorem factor (c d : Control) :
    Compatible c d ↔ ∃ f : View → View, ∀ x, view (c x) = f (view x) ∧
                                                   view (d x) = f (view x) := by
  constructor
  · intro h
    refine ⟨fun q => view (d (q.1,false,q.2)), ?_⟩
    intro x
    have e : view x = view ((view x).1,false,(view x).2) := by
      simp [view]
    exact ⟨h x _ e,(h x x rfl).symm.trans (h x _ e)⟩
  · rintro ⟨f,h⟩ x y e
    rw [(h x).1,(h y).2,e]
end Freedom
