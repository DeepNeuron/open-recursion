import Std
/- General results for deterministic systems with an observation after any word. -/
namespace Freedom
structure System (X K : Type) where
  start : X
  out : X → Bool
  move : X → K → X

variable {X Y K : Type} (m : System X K) (n : System Y K)
def run (x : X) : List K → X
  | [] => x
  | a::w => run (m.move x a) w

def atWord (w : List K) := run m m.start w
def read (w : List K) := m.out (atWord m w)
def Agree := ∀ w, read m w = read n w

theorem run_append (x : X) (u v : List K) :
    run m x (u ++ v) = run m (run m x u) v := by
  induction u generalizing x with
  | nil => rfl
  | cons a u ih => exact ih _

theorem next (u : List K) (a : K) :
    atWord m (u ++ [a]) = m.move (atWord m u) a := by
  unfold atWord
  rw [run_append]
  rfl

def Closed (R : X → Y → Prop) :=
  ∀ x y, R x y → (m.out x = n.out y ∧ ∀ a, R (m.move x a) (n.move y a))

theorem all_words {R : X → Y → Prop} (c : Closed m n R)
    (origin : R m.start n.start) : Agree m n := by
  have go (x : X) (y : Y) (w : List K) (h : R x y) :
      m.out (run m x w) = n.out (run n y w) := by
    induction w generalizing x y with
    | nil => exact (c x y h).1
    | cons a w ih => exact ih _ _ ((c x y h).2 a)
  exact fun w => go _ _ w origin

-- A policy sees a reading before deciding the next key. A fixed sequence
-- of random coins, if used, is part of the policy's initial memory.
variable {P : Type}
def trace (policy : P → Bool → K × P) (p : P) (x : X) : Nat → List Bool
  | 0 => [m.out x]
  | d+1 =>
    let a := policy p (m.out x)
    m.out x :: trace policy a.2 (m.move x a.1) d

theorem adaptive {R : X → Y → Prop} (c : Closed m n R)
    (policy : P → Bool → K × P) (d : Nat) (p : P) (x : X) (y : Y) (h : R x y) :
    trace m policy p x d = trace n policy p y d := by
  induction d generalizing x y p with
  | zero => simp only [trace,(c x y h).1]
  | succ d ih =>
    simp only [trace,(c x y h).1]
    exact congrArg (List.cons _) (ih _ _ _ ((c x y h).2 _))

def Reachable := ∀ x, ∃ w, atWord m w = x
def Separated := ∀ x y, (∀ w, m.out (run m x w) = m.out (run m y w)) → x = y
def SameReturns := ∀ u v, atWord m u = atWord m v ↔ atWord n u = atWord n v

structure Renames (f : X → Y) : Prop where
  inj : ∀ x y, f x = f y → x = y
  onto : ∀ y, ∃ x, f x = y
  root : f m.start = n.start
  lamp : ∀ x, m.out x = n.out (f x)
  step : ∀ x a, f (m.move x a) = n.move (f x) a

theorem transport {f : X → Y} (iso : Renames m n f) (w : List K) :
    f (atWord m w) = atWord n w := by
  have go (x : X) (u : List K) : f (run m x u) = run n (f x) u := by
    induction u generalizing x with
    | nil => rfl
    | cons a u ih => simp only [run,ih,iso.step]
  unfold atWord
  rw [go,iso.root]

theorem iso_iff (rm : Reachable m) (rn : Reachable n) :
    (∃ f, Renames m n f) ↔ Agree m n ∧ SameReturns m n := by
  constructor
  · rintro ⟨f,h⟩
    constructor
    · intro w
      exact (h.lamp _).trans (congrArg n.out (transport m n h w))
    · intro u v
      rw [← transport m n h u,← transport m n h v]
      exact ⟨congrArg f,h.inj _ _⟩
  · rintro ⟨obs,eq⟩
    let addr (x : X) := Classical.choose (rm x)
    have hx (x : X) : atWord m (addr x) = x := Classical.choose_spec (rm x)
    let f := fun x => atWord n (addr x)
    have go (w : List K) : f (atWord m w) = atWord n w :=
      (eq _ _).mp (hx _)
    refine ⟨f,?_,?_,go [],?_,?_⟩
    · intro x y h
      exact (hx x).symm.trans (((eq _ _).mpr h).trans (hx y))
    · intro y
      obtain ⟨w,rfl⟩ := rn y
      exact ⟨_,go w⟩
    · intro x
      obtain ⟨w,rfl⟩ := rm x
      rw [go]
      exact obs w
    · intro x a
      obtain ⟨w,rfl⟩ := rm x
      rw [← next,go,go,next]

theorem returns_of_separated (a : Agree m n) (s : Separated n)
    {u v : List K} (e : atWord m u = atWord m v) : atWord n u = atWord n v := by
  apply s
  intro w
  have aux (t : List K) :
      m.out (run m (atWord m t) w) = n.out (run n (atWord n t) w) := by
    unfold atWord
    rw [← run_append,← run_append]
    exact a _
  rw [← aux,← aux,e]

theorem minimal_unique (rm : Reachable m) (rn : Reachable n)
    (sm : Separated m) (sn : Separated n) (a : Agree m n) :
    ∃ f, Renames m n f ∧ ∀ g, Renames m n g → g = f := by
  have eq : SameReturns m n := fun _ _ =>
    ⟨returns_of_separated m n a sn,returns_of_separated n m (fun w => (a w).symm) sm⟩
  obtain ⟨f,h⟩ := (iso_iff m n rm rn).mpr ⟨a,eq⟩
  refine ⟨f,h,?_⟩
  intro g hg
  funext x
  obtain ⟨w,rfl⟩ := rm x
  exact (transport m n hg w).trans (transport m n h w).symm
end Freedom
