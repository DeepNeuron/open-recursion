import Charts

namespace OrbitLoop

def D : M := ⟨0,3,3,0⟩
def S : M := ⟨0,1,1,0⟩
def N : M := ⟨3,0,0,3⟩

def panel (m : M) (rotate : Bool) : Circuit :=
  if rotate then ⟨m,D,D⟩ else ⟨D,D,m⟩

theorem valid (i : Bool) : Good (panel S i) ∧ Good (panel N i) := by
  cases i <;> unfold Good Reversible <;> decide

theorem returns (i : Bool) (p : F) :
    loop (panel S i) p = act S p ∧ loop (panel N i) p = act N p := by
  have h : ∀ r : Bool, ∀ x y : R,
      loop (panel S r) (x,y) = act S (x,y) ∧
      loop (panel N r) (x,y) = act N (x,y) := by decide
  exact h i p.1 p.2

theorem counts (i : Bool) : Lists (panel S i) line ∧ Lists (panel N i) box := by
  cases i <;> unfold Lists <;> decide

-- The first parameter adds modulo four. The second parameter adds bitwise.
def xor4 (i j : R) : R := ⟨(i.val ^^^ j.val) % 4, Nat.mod_lt _ (by decide)⟩

theorem tables : ∀ i j : R, add (line i) (line j) = line (i+j) ∧
    add (box i) (box j) = box (xor4 i j) := by decide

-- Even on fixed points alone, no injective map can preserve doubling.
theorem no_embedding (f : F → F)
    (into : ∀ i, act N (f (line i)) = f (line i))
    (double : ∀ i, f (add (line i) (line i)) = add (f (line i)) (f (line i))) :
    f (line 2) = f (line 0) := by
  have h : ∀ x y : R, act N (x,y) = (x,y) → add (x,y) (x,y) = (0,0) := by decide
  have e (i : R) : f (add (line i) (line i)) = (0,0) :=
    (double i).trans (h _ _ (into i))
  exact (e 1).trans (e 0).symm

theorem no_gluing (i j : Bool) : ¬ Glues true (panel S i) (panel N j) := by
  intro h
  obtain ⟨u,e⟩ := (criterion (valid i).1 (valid j).2).mp h
  have fixed : ∀ r : R, act S (line r) = line r := by decide
  have into (r : R) : act N (u.f (line r)) = u.f (line r) := by
    have q := e (line r)
    rw [(returns i _).1, fixed, (returns j _).2] at q
    exact q.symm
  have eq := congrArg u.g (no_embedding u.f into (fun _ => u.law rfl _ _))
  rw [u.left, u.left] at eq
  exact (by decide : line 2 ≠ line 0) eq

theorem rewrites (i j : Bool) :
    Glues true (panel S i) (panel S j) ∧ Glues true (panel N i) (panel N j) := by
  constructor
  · apply (criterion (valid i).1 (valid j).1).mpr
    exact ⟨unitChart true, fun x => (returns i x).1.trans (returns j x).1.symm⟩
  · apply (criterion (valid i).2 (valid j).2).mpr
    exact ⟨unitChart true, fun x => (returns i x).2.trans (returns j x).2.symm⟩

-- A permutation and its inverse, checked at all sixteen inputs.
def pick (a b c d : F) (i : R) := if i = 0 then a else if i = 1 then b else if i = 2 then c else d
def perm (p : F) : F :=
  pick (pick (0,0) (0,1) (1,0) (1,1) p.2) (pick (0,3) (0,2) (1,2) (1,3) p.2)
       (pick (3,0) (3,2) (2,0) (2,1) p.2) (pick (3,3) (3,1) (2,3) (2,2) p.2) p.1
def back (p : F) : F :=
  pick (pick (0,0) (0,1) (1,1) (1,0) p.2) (pick (0,2) (0,3) (1,2) (1,3) p.2)
       (pick (2,2) (2,3) (3,3) (3,2) p.2) (pick (2,0) (3,1) (2,1) (3,0) p.2) p.1

def plain : Chart false where
  f := perm
  g := back
  left p := (by decide : ∀ x y : R, back (perm (x,y)) = (x,y)) p.1 p.2
  right p := (by decide : ∀ x y : R, perm (back (x,y)) = (x,y)) p.1 p.2
  law h := by contradiction

theorem set_gluing (i j : Bool) : Glues false (panel S i) (panel N j) := by
  apply (criterion (valid i).1 (valid j).2).mpr
  refine ⟨plain, fun x => ?_⟩
  rw [(returns i _).1, (returns j _).2]
  exact (by decide : ∀ a b : R, perm (act S (a,b)) = act N (perm (a,b))) x.1 x.2

end OrbitLoop
