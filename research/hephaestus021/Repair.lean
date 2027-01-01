import Detector

namespace Closure.Detector

/- One optimal shared-source repair. Drop 34, retain 56, 35/46 and
   36/45 (the latter two are paired sources) and take 3,4,5 separately. -/
structure Audit where
  a : Nat
  b : Nat
  c : Nat
  cd : Nat
  v : Pair
  w : Pair

def readEight (x : World) : Audit :=
  ⟨x.a, x.b, x.c, x.c+x.d, (signal x).v, (signal x).w⟩

def cost (x y : Audit) :=
  diff x.a y.a + diff x.b y.b + diff x.c y.c + diff x.cd y.cd +
    block x.v y.v + block x.w y.w

theorem cost_tri (x y r : Audit) : cost x y ≤ cost x r + cost y r := by
  have := diff_tri x.a y.a r.a
  have := diff_tri x.b y.b r.b
  have := diff_tri x.c y.c r.c
  have := diff_tri x.cd y.cd r.cd
  have := block_tri x.v y.v r.v
  have := block_tri x.w y.w r.w
  unfold cost
  omega

theorem detect (i j : Nat) : diff i j = 0 → i = j := by
  simp [diff]

theorem block_detect (x y : Pair) (h : block x y = 0) :
    x.1 = y.1 ∧ x.2 = y.2 := by
  unfold block at h
  exact pair_zero x y (by omega)

/-- If d differs, each of (a,ad), (b,bd), (c,cd) costs a source.
    If d agrees, any changed singleton costs a second source with d
    and a third through another pair or another singleton. -/
theorem eight_separate (x y : World) (small : cost (readEight x) (readEight y) ≤ 2) :
    x = y := by
  have ha := detect x.a y.a
  have hb := detect x.b y.b
  have hc := detect x.c y.c
  have hd := detect (x.c+x.d) (y.c+y.d)
  have hv := block_detect (signal x).v (signal y).v
  have hw := block_detect (signal x).w (signal y).w
  simp only [cost, readEight, signal] at small hv hw
  have eq : x.a = y.a ∧ x.b = y.b ∧ x.c = y.c ∧ x.d = y.d := by omega
  cases x
  cases y
  simp_all

theorem eight_recover (x y : World) (r : Audit)
    (hx : cost (readEight x) r ≤ 1) (hy : cost (readEight y) r ≤ 1) : x = y := by
  have := cost_tri (readEight x) (readEight y) r
  exact eight_separate x y (by omega)

/-- A new unobserved shell breaks identification even with perfect
    instruments. Keep the total hidden cap of four. -/
def extendedQ (x : World) (outside : Nat) := 2 + total x + outside ≤ 4

theorem blind_shell :
    ∃ (x y : World) (i j : Nat), total x + i ≤ 4 ∧ total y + j ≤ 4 ∧
      readEight x = readEight y ∧ extendedQ x i ∧ ¬ extendedQ y j := by
  refine ⟨⟨0,0,0,0⟩, ⟨0,0,0,0⟩, 0, 3, by decide, by decide, rfl, ?_⟩
  unfold extendedQ
  decide

#print axioms cost_tri
#print axioms detect
#print axioms block_detect
#print axioms eight_separate
#print axioms eight_recover
#print axioms blind_shell

end Closure.Detector
