import Panel

namespace OrbitLoop

def add (p q : F) : F := (p.1 + q.1, p.2 + q.2)
def Additive (f : F → F) := ∀ x y, f (add x y) = add (f x) (f y)

theorem linear (m : M) : Additive (act m) := by
  have dist : ∀ a x y : R, a * (x+y) = a*x + a*y := by decide
  have shuffle : ∀ a b c d : R, (a+b)+(c+d) = (a+c)+(b+d) := by decide
  intro x y
  simp only [act, add, dist]
  exact Prod.ext (shuffle _ _ _ _) (shuffle _ _ _ _)

-- k = true asks the chart to preserve addition as well as being bijective.
structure Chart (k : Bool) where
  f : F → F
  g : F → F
  left : ∀ x, g (f x) = x
  right : ∀ x, f (g x) = x
  law : k = true → Additive f

variable {k : Bool}

def unitChart (k : Bool) : Chart k :=
  ⟨id, id, fun _ => rfl, fun _ => rfl, fun _ _ _ => rfl⟩

theorem undo {m : M} (h : Reversible m) (x : F) : act m (act m x) = x := h x.1 x.2

def extend {m n : M} (hm : Reversible m) (hn : Reversible n) (u : Chart k) : Chart k where
  f x := act n (u.f (act m x))
  g x := act m (u.g (act n x))
  left x := by rw [undo hn, u.left, undo hm]
  right x := by rw [undo hm, u.right, undo hn]
  law h x y := by dsimp only; rw [linear m, u.law h, linear n]

def Square (m n : M) (u v : Chart k) := ∀ x, v.f (act m x) = act n (u.f x)

theorem step {m n : M} (hm : Reversible m) (hn : Reversible n) (u : Chart k) :
    Square m n u (extend hm hn u) := by
  intro x
  change act n (u.f (act m (act m x))) = _
  rw [undo hm]

-- Starting at any vertex gives all three possible edge deletions.
theorem local_path {a b c d : M} (ha : Reversible a) (hb : Reversible b)
    (hc : Reversible c) (hd : Reversible d) (u : Chart k) :
    ∃ v w, Square a c u v ∧ Square b d v w :=
  ⟨_, _, step ha hc u, step hb hd (extend ha hc u)⟩

def Good (t : Circuit) := Reversible t.ab ∧ Reversible t.bc ∧ Reversible t.ca
def Glues (k : Bool) (s t : Circuit) :=
  ∃ u v w : Chart k, Square s.ab t.ab u v ∧ Square s.bc t.bc v w ∧ Square s.ca t.ca w u

def Conjugates (s t : Circuit) (u : Chart k) := ∀ x, u.f (loop s x) = loop t (u.f x)

-- A closing chart is equivalent to conjugacy of the two return maps.
theorem criterion {s t : Circuit} (hs : Good s) (ht : Good t) :
    Glues k s t ↔ ∃ u : Chart k, Conjugates s t u := by
  constructor
  · rintro ⟨u,v,w,h,j,l⟩
    refine ⟨u, fun x => ?_⟩
    unfold loop
    rw [l, j, h]
  · rintro ⟨u, e⟩
    obtain ⟨v,w,h,j⟩ := local_path hs.1 hs.2.1 ht.1 ht.2.1 u
    refine ⟨u,v,w,h,j,fun x => ?_⟩
    have eq := e (act s.ab (act s.bc x))
    unfold loop at eq
    rw [undo hs.1, undo hs.2.1, ← h, undo hs.1, ← j, undo hs.2.1] at eq
    exact eq

-- The two path values are forced, so counting fixed roots counts sections.
def Section (s : Circuit) (x y z : F) :=
  act s.ab x = y ∧ act s.bc y = z ∧ act s.ca z = x

theorem sections (s : Circuit) (x y z : F) :
    Section s x y z ↔ y = act s.ab x ∧ z = act s.bc (act s.ab x) ∧ loop s x = x := by
  constructor
  · rintro ⟨rfl,rfl,h⟩
    exact ⟨rfl,rfl,h⟩
  · rintro ⟨rfl,rfl,h⟩
    exact ⟨rfl,rfl,h⟩

theorem section_add {s : Circuit} {x y z u v w : F}
    (h : Section s x y z) (j : Section s u v w) :
    Section s (add x u) (add y v) (add z w) := by
  unfold Section
  rw [linear, linear, linear, h.1, h.2.1, h.2.2, j.1, j.2.1, j.2.2]
  exact ⟨rfl,rfl,rfl⟩

end OrbitLoop
