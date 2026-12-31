import Foundations
namespace Freedom
abbrev Cell := Bool × Bool × Bool
abbrev View := Bool × Bool
abbrev Control := Cell → Cell
inductive Key | A | B | C | Reset deriving DecidableEq, Repr
open Key
abbrev Word := List Key

def view (x : Cell) : View := (x.1, x.2.1 ^^ x.2.2)
def orbit (x : Cell) : Cell := ((view x).2, x.2.2, !(x.1 ^^ x.2.1))
def echo (x : Cell) : Cell := ((view x).2, (view x).2, !x.1)
def turn (x : Cell) : Cell := (!x.1, x.2.1, !x.2.2)
def home : Cell := (true,false,false)
def sys (a c : Control) : System Cell Key where
  start := home
  out := Prod.fst
  move x k := match k with
    | A => a x
    | B => turn x
    | C => c x
    | Reset => home

-- The exact two-bit predictive law of LeanDuet V.
def lamp : System View Key where
  start := (true,false)
  out := Prod.fst
  move q k := match k with
    | A => (q.2, !(q.1 ^^ q.2))
    | B => (!q.1,!q.2)
    | C => q
    | Reset => (true,false)

theorem commute (x : Cell) :
    view (orbit x) = lamp.move (view x) A ∧
    view (echo x) = lamp.move (view x) A ∧
    view (turn x) = lamp.move (view x) B := by
  rcases x with ⟨l,r,s⟩
  cases l <;> cases r <;> cases s <;> decide

theorem projection (a : Control) (ha : a=orbit ∨ a=echo) :
    Closed (sys a id) lamp (fun x q => view x = q) := by
  intro x q h
  subst q
  refine ⟨rfl,?_⟩
  intro k
  cases k
  · rcases ha with rfl|rfl
    · exact (commute x).1
    · exact (commute x).2.1
  · exact (commute x).2.2
  · rfl
  · rfl

theorem old_law :
    Agree (sys orbit id) lamp ∧ Agree (sys echo id) lamp :=
  ⟨all_words _ _ (projection orbit (.inl rfl)) rfl,
   all_words _ _ (projection echo (.inr rfl)) rfl⟩

theorem lamp_separated : Separated lamp := by
  intro x y h
  exact Prod.ext (h []) (h [A])

theorem lamp_reachable : Reachable lamp := by
  rintro ⟨l,h⟩
  cases l <;> cases h
  · exact ⟨[A],rfl⟩
  · exact ⟨[B],rfl⟩
  · exact ⟨[],rfl⟩
  · exact ⟨[A,B],rfl⟩

-- Each precise state is reachable on both machines by the SAME word.
def address : Cell → Word
  | (false,false,false) => [A]
  | (false,false,true) => [B]
  | (false,true,false) => [B,A,B]
  | (false,true,true) => [A,B,A,B]
  | (true,false,false) => []
  | (true,false,true) => [A,B]
  | (true,true,false) => [A,B,A]
  | (true,true,true) => [B,A]
theorem access (c d : Control) (x : Cell) :
    atWord (sys orbit c) (address x) = x ∧ atWord (sys echo d) (address x) = x ∧
    (address x).length ≤ 4 := by
  rcases x with ⟨l,r,s⟩
  cases l <;> cases r <;> cases s <;> exact ⟨rfl,rfl,by decide⟩

theorem reached (c d : Control) :
    Reachable (sys orbit c) ∧ Reachable (sys echo d) :=
  ⟨fun x => ⟨address x,(access c d x).1⟩,fun x => ⟨address x,(access c d x).2.1⟩⟩

def undoA (x : Cell) : Cell :=
  (!(x.2.2 ^^ (x.1 ^^ x.2.1)), x.1 ^^ x.2.1, x.2.1)
theorem orbit_inverse (x : Cell) :
    undoA (orbit x) = x ∧ orbit (undoA x) = x ∧ turn (turn x) = x := by
  rcases x with ⟨l,r,s⟩
  cases l <;> cases r <;> cases s <;> decide

theorem echo_merges :
    home ≠ (true,true,true) ∧ echo home = echo (true,true,true) := by decide

-- A state-equality measurement can distinguish without naming any cell.
theorem collision (c d : Control) :
    atWord (sys orbit c) [A] ≠ atWord (sys orbit c) [B,A,A] ∧
    atWord (sys echo d) [A] = atWord (sys echo d) [B,A,A] := by
  exact ⟨fun h => Bool.noConfusion (congrArg (fun x : Cell => x.2.1) h),rfl⟩

theorem not_renaming (c d : Control) : ¬ ∃ f, Renames (sys orbit c) (sys echo d) f := by
  intro h
  have ret := ((iso_iff _ _ (reached c d).1 (reached c d).2).mp h).2
  exact (collision c d).1 ((ret [A] [B,A,A]).mpr (collision c d).2)

-- These states have distinct internal coordinates but identical macroscopic futures.
def twin (x : Cell) : Cell := (x.1,!x.2.1,!x.2.2)
theorem paired (x y : Cell) : view x = view y ↔ x = y ∨ twin x = y := by
  rcases x with ⟨l,r,s⟩
  rcases y with ⟨j,t,u⟩
  cases l <;> cases r <;> cases s <;> cases j <;> cases t <;> cases u <;> decide

theorem futures (a : Control) (ha : a=orbit ∨ a=echo) (x y : Cell) :
    (∀ w, (run (sys a id) x w).1 = (run (sys a id) y w).1) ↔ view x = view y := by
  constructor
  · intro h
    refine Prod.ext (h []) ?_
    rcases ha with rfl|rfl <;> exact h [A]
  · intro h w
    have go (z : Cell) (u : Word) :
        view (run (sys a id) z u) = run lamp (view z) u := by
      induction u generalizing z with
      | nil => rfl
      | cons k u ih =>
        rw [run,run,ih]
        exact congrArg (fun q => run lamp q u) (((projection a ha) z (view z) rfl).2 k)
    have e : view (run (sys a id) x w) = view (run (sys a id) y w) := by rw [go,go,h]
    exact congrArg (fun v : View => v.1) e
end Freedom
