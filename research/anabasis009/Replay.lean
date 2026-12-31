import Machine

namespace Necessity
open Op

-- Replaying before a row, after a row, or even before testing the outer
-- stream gives different control graphs. They agree on pulse counts.
def afterRow : Code := [stop, L 2 0, R 3 4, pulse 2, right 1]
def beforeRow : Code := [stop, L 2 0, right 3, R 4 1, pulse 3]
def beforeTest : Code := [stop, right 2, L 3 0, R 4 1, pulse 3]

private theorem scan {g : Code} {x y i j k a n : Nat}
    (read : g.getD i stop = R j k) (emit : g.getD j stop = pulse i)
    (exit : Emits g x y ⟨k,a,0⟩ n) (b : Nat) :
    Emits g x y ⟨i,a,b⟩ (n+b) := by
  induction b with
  | zero =>
    exact more (d := 0) (by simp only [step,read]) exit
  | succ b ih =>
    refine more (u := ⟨j,a,b⟩) (d := 0) (by simp only [step,read]) ?_
    exact more (d := 1) (by simp only [step,emit]) ih

theorem afterLaw : ProductLaw afterRow := by
  intro x y
  suffices ∀ a, Emits afterRow x y ⟨1,a,y⟩ (a*y) from this x
  intro a
  induction a with
  | zero =>
    rw [Nat.zero_mul]
    exact more (u := ⟨0,0,y⟩) (d := 0) rfl (finish rfl)
  | succ a ih =>
    rw [Nat.succ_mul]
    refine more (u := ⟨2,a,y⟩) (d := 0) rfl ?_
    exact scan (j := 3) (k := 4) rfl rfl (more (d := 0) rfl ih) y

theorem beforeLaw : ProductLaw beforeRow := by
  intro x y
  suffices ∀ a b, Emits beforeRow x y ⟨1,a,b⟩ (a*y) from this x y
  intro a
  induction a with
  | zero =>
    intro b
    rw [Nat.zero_mul]
    exact more (u := ⟨0,0,b⟩) (d := 0) rfl (finish rfl)
  | succ a ih =>
    intro b
    rw [Nat.succ_mul]
    refine more (u := ⟨2,a,b⟩) (d := 0) rfl ?_
    refine more (u := ⟨3,a,y⟩) (d := 0) rfl ?_
    exact scan (j := 4) (k := 1) rfl rfl (ih 0) y

theorem testLaw : ProductLaw beforeTest := by
  intro x y
  suffices ∀ a b, Emits beforeTest x y ⟨1,a,b⟩ (a*y) from this x y
  intro a
  induction a with
  | zero =>
    intro b
    rw [Nat.zero_mul]
    refine more (u := ⟨2,0,y⟩) (d := 0) rfl ?_
    exact more (u := ⟨0,0,y⟩) (d := 0) rfl (finish rfl)
  | succ a ih =>
    intro b
    rw [Nat.succ_mul]
    refine more (u := ⟨2,a+1,y⟩) (d := 0) rfl ?_
    refine more (u := ⟨3,a,y⟩) (d := 0) rfl ?_
    exact scan (j := 4) (k := 1) rfl rfl (ih 0) y

def flipOp : Op → Op
  | L i j => R i j
  | R i j => L i j
  | left i => right i
  | right i => left i
  | op => op

def swap (s : State) : State := ⟨s.pc,s.b,s.a⟩

private theorem flipStep (g : Code) (x y : Nat) (s : State) :
    step (g.map flipOp) y x (swap s) =
      (step g x y s).map (fun p => (swap p.1,p.2)) := by
  simp only [step,swap,List.getD_eq_getElem?_getD,List.getElem?_map]
  cases h : g[s.pc]? with
  | none => rfl
  | some op => cases op <;> cases s.a <;> cases s.b <;> rfl

theorem flipExec {g : Code} {s : State} {x y t n : Nat} (h : Exec g y x s t n) :
    Exec (g.map flipOp) x y (swap s) t n := by
  induction h with
  | done e => exact .done (by rw [flipStep,e]; rfl)
  | @go s u t n d e _ ih =>
    exact .go (u := swap u) (d := d) (by rw [flipStep,e]; rfl) ih

theorem mirror {g : Code} (law : ProductLaw g) : ProductLaw (g.map flipOp) := by
  intro x y
  obtain ⟨t,h⟩ := law y x
  rw [Nat.mul_comm]
  exact ⟨t,flipExec h⟩

-- Any finite square of rewards also admits a different world.
def rival (bound x y : Nat) :=
  x*y + (if bound < x ∧ bound < y then 1 else 0)

theorem rivalAgrees (b x y : Nat) (h : x ≤ b ∨ y ≤ b) : rival b x y = x*y := by
  simp [rival, show ¬(b < x ∧ b < y) by omega]

theorem rivalSeparates (b : Nat) {g : Code} (law : ProductLaw g) :
    ¬ Emits g (b+1) (b+1) ⟨1,b+1,b+1⟩ (rival b (b+1) (b+1)) := by
  rintro ⟨_,h⟩
  obtain ⟨_,r⟩ := law (b+1) (b+1)
  have := (unique r h).2
  simp [rival] at this

end Necessity
