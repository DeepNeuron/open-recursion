import Std

/- Four witnesses to one existence statement. Read each circuit from left
   to right, with the third edge returning to the starting vertex. -/
namespace OrbitLoop

abbrev R := Fin 4
abbrev F := R × R

structure M where
  a : R
  b : R
  c : R
  d : R
  deriving DecidableEq, Repr

def act (m : M) (p : F) : F :=
  (m.a * p.1 + m.b * p.2, m.c * p.1 + m.d * p.2)

structure Circuit where
  ab : M
  bc : M
  ca : M
  deriving DecidableEq, Repr

def loop (t : Circuit) (x : F) := act t.ca (act t.bc (act t.ab x))
def Reversible (m : M) := ∀ x y : R, act m (act m (x,y)) = (x,y)
def Lists (t : Circuit) (p : R → F) :=
  (∀ i j, p i = p j → i = j) ∧
  (∀ x y : R, loop t (x,y) = (x,y) ↔
    p 0 = (x,y) ∨ p 1 = (x,y) ∨ p 2 = (x,y) ∨ p 3 = (x,y))

def Goal := ∃ t : Circuit, Reversible t.ab ∧ Reversible t.bc ∧ Reversible t.ca ∧
    ∃ p, Lists t p

theorem link (m : M) (h : ∀ x y : R, act m (act m (x,y)) = (x,y)) :
    Reversible m := h

theorem close {a b c : M} (ha : Reversible a) (hb : Reversible b) (hc : Reversible c)
    (p : R → F) (hp : Lists ⟨a,b,c⟩ p) : Goal :=
  ⟨⟨a,b,c⟩, ha, hb, hc, p, hp⟩

def line (x : R) : F := (x,x)
def box (x : R) : F := (if x < 2 then 0 else 2, if x = 0 ∨ x = 2 then 0 else 2)

theorem larch : Goal := by
  exact close
    (link ⟨0,3,3,0⟩ (by decide))
    (link ⟨0,3,3,0⟩ (by decide))
    (link ⟨0,1,1,0⟩ (by decide))
    line (by unfold Lists; decide)

theorem aspen : Goal := by
  exact close
    (link ⟨0,3,3,0⟩ (by decide))
    (link ⟨0,3,3,0⟩ (by decide))
    (link ⟨3,0,0,3⟩ (by decide))
    box (by unfold Lists; decide)

theorem hazel : Goal := by
  have u := link ⟨0,1,1,0⟩ (by decide)
  have v := link ⟨0,3,3,0⟩ (by decide)
  have w := link ⟨0,3,3,0⟩ (by decide)
  exact close u v w line (by unfold Lists; decide)

theorem cedar : Goal := by
  have u := link ⟨3,0,0,3⟩ (by decide)
  have v := link ⟨0,3,3,0⟩ (by decide)
  have w := link ⟨0,3,3,0⟩ (by decide)
  exact close u v w box (by unfold Lists; decide)

end OrbitLoop
