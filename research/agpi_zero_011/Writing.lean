import Std

namespace Writing
abbrev Event := Bool × Bool
abbrev View := Bool × Bool
abbrev Site := Bool × Bool × Bool

inductive Cover where
  | left | middle | right
  deriving DecidableEq
open Cover

def visible (w : Site) : Cover → View
  | left => (w.2.1, w.2.2)
  | middle => (w.1, w.2.2)
  | right => (w.1, w.2.1)

def bitCost (a : Bool) : Nat := if a then 1 else 0
def moves (w : Site) := bitCost w.1 + bitCost w.2.1 + bitCost w.2.2
def sum4 (f : Event → Nat) :=
  f (false,false) + f (false,true) + f (true,false) + f (true,true)

structure Policy where
  bits : Nat
  inspect : Bool
  memory : Event → View
  zero : bits = 0 → ∀ x, memory x = (false,false)
  narrow : bits ≤ 1 → ∀ x, (memory x).2 = false
  write : Event → Site
  read : View → Cover → View → Event

def answer (p : Policy) (h : Cover) (x : Event) :=
  p.read (p.memory x) h (if p.inspect then visible (p.write x) h else (false,false))

def misses (p : Policy) (h : Cover) :=
  sum4 fun x => if answer p h x = x then 0 else 1
def errors (p : Policy) := misses p left + misses p middle + misses p right
def loss (price : Nat) (p : Policy) :=
  12*price*p.bits + (if p.inspect then 24 else 0) +
  3*sum4 (fun x => moves (p.write x)) + 40*errors p

def Exact (p : Policy) := ∀ h x, answer p h x = x

theorem noMistakes (p : Policy) (h : errors p = 0) : Exact p := by
  intro i x
  have z : misses p i = 0 := by unfold errors at h; cases i <;> omega
  have single : (if answer p i x = x then 0 else 1) = 0 := by
    simp only [misses, sum4] at z
    obtain ⟨a,b⟩ := x
    cases a <;> cases b <;> omega
  split at single <;> first | assumption | contradiction

theorem oneBitFails (f : Event → Bool) (g : Bool → Event) : ¬ ∀ x, g (f x) = x := by
  intro ok
  have inj (x y : Event) (e : f x = f y) : x = y :=
    (ok x).symm.trans ((congrArg g e).trans (ok y))
  have opp {a b : Bool} (ne : a ≠ b) : b = !a := by cases a <;> cases b <;> simp_all
  have a : f (false,false) ≠ f (false,true) := fun e => (by decide : (false,false) ≠ (false,true)) (inj _ _ e)
  have b : f (false,false) ≠ f (true,false) := fun e => (by decide : (false,false) ≠ (true,false)) (inj _ _ e)
  have c := inj _ _ ((opp a).trans (opp b).symm)
  contradiction

theorem blind (p : Policy) (n : p.bits ≤ 1) (b : p.inspect = false) :
    3 ≤ errors p := by
  have miss (h : Cover) : 1 ≤ misses p h := by
    by_cases z : misses p h = 0
    · exfalso
      apply oneBitFails (fun x => (p.memory x).1) (fun v => p.read (v,false) h (false,false))
      intro x
      have eq : ((p.memory x).1, false) = p.memory x := Prod.ext rfl (p.narrow n x).symm
      have single : (if answer p h x = x then 0 else 1) = 0 := by
        simp only [misses, sum4] at z
        obtain ⟨a,b⟩ := x
        cases a <;> cases b <;> omega
      simp only [answer,b, Bool.false_eq_true, ↓reduceIte] at single
      rw [eq]
      split at single <;> first | assumption | contradiction
    · omega
  unfold errors
  have := miss left
  have := miss middle
  have := miss right
  omega

set_option maxRecDepth 4000 in
set_option maxHeartbeats 1000000 in
theorem balance : ∀ a b c d : View,
    (a ≠ b ∧ a ≠ c ∧ a ≠ d ∧ b ≠ c ∧ b ≠ d ∧ c ≠ d) →
    bitCost a.1 + bitCost b.1 + bitCost c.1 + bitCost d.1 = 2 ∧
    bitCost a.2 + bitCost b.2 + bitCost c.2 + bitCost d.2 = 2 := by
  rintro ⟨a,b⟩ ⟨c,d⟩ ⟨e,f⟩ ⟨g,h⟩
  revert a b c d e f g h
  decide

theorem sixMoves (p : Policy) (n : p.bits = 0) (yes : p.inspect = true) (ok : Exact p) :
    sum4 (fun x => moves (p.write x)) = 6 := by
  have two (h : Cover) :
      sum4 (fun x => bitCost (visible (p.write x) h).1) = 2 ∧
      sum4 (fun x => bitCost (visible (p.write x) h).2) = 2 := by
    have separates (x y : Event) (ne : x ≠ y) :
        visible (p.write x) h ≠ visible (p.write y) h := by
      intro e
      apply ne
      have same : answer p h x = answer p h y := by
        simp [answer, yes, p.zero n, e]
      exact (ok h x).symm.trans (same.trans (ok h y))
    apply balance
    exact ⟨separates _ _ (by decide), separates _ _ (by decide),
           separates _ _ (by decide), separates _ _ (by decide),
           separates _ _ (by decide), separates _ _ (by decide)⟩
  have a := two left
  have b := two right
  simp only [sum4,visible,moves] at a b ⊢
  omega

theorem necessary (p : Policy) (low : loss 4 p ≤ 42) :
    p.bits = 0 ∧ p.inspect = true ∧ Exact p ∧ loss 4 p = 42 := by
  unfold loss at low ⊢
  have z : p.bits = 0 := by omega
  have y : p.inspect = true := by
    cases e : p.inspect
    · have := blind p (by omega) e
      omega
    · rfl
  rw [y, if_pos rfl] at low ⊢
  have ok := noMistakes p (by omega)
  have := sixMoves p z y ok
  exact ⟨z, rfl, ok, by omega⟩

theorem lower (p : Policy) : 42 ≤ loss 4 p := by
  by_cases e : loss 4 p ≤ 42
  · rw [(necessary p e).2.2.2]; exact Nat.le_refl _
  · omega

theorem cheap (p : Policy) (low : loss 1 p ≤ 24) :
    p.bits = 2 ∧ p.inspect = false ∧ loss 1 p = 24 := by
  unfold loss at low ⊢
  cases y : p.inspect
  · rw [y] at low
    simp only [Bool.false_eq_true, ↓reduceIte] at low ⊢
    by_cases n : p.bits ≤ 1
    · have := blind p n y
      omega
    · exact ⟨by omega, True.intro, by omega⟩
  · rw [y, if_pos rfl] at low
    have := sixMoves p (by omega) y (noMistakes p (by omega))
    omega

def publicCode : Policy where
  bits := 0
  inspect := true
  memory _ := (false,false)
  zero _ _ := rfl
  narrow _ _ := rfl
  write x := (x.1,x.2,xor x.1 x.2)
  read _ h v := match h with
    | left => (xor v.1 v.2, v.1)
    | middle => (v.1, xor v.1 v.2)
    | right => v

def privateCode : Policy where
  bits := 2
  inspect := false
  memory x := x
  zero h := by contradiction
  narrow h := by omega
  write _ := (false,false,false)
  read v _ _ := v

theorem witnesses : loss 4 publicCode = 42 ∧ loss 1 privateCode = 24 := by decide

theorem replaceTrace (p : Policy) (low : loss 4 p ≤ 42) (h : Cover) (x donor : Event) :
    p.read (p.memory x) h (visible (p.write donor) h) = donor := by
  obtain ⟨n,y,ok,_⟩ := necessary p low
  simpa [answer, y, p.zero n] using ok h donor

#print axioms lower
#print axioms necessary
#print axioms cheap
#print axioms witnesses
#print axioms oneBitFails
#print axioms replaceTrace
end Writing

namespace Writing

abbrev A : Event := (false,false)
abbrev B : Event := (false,true)
abbrev C : Event := (true,false)
abbrev D : Event := (true,true)

def faithful (f : Event → View) := ∀ x y, f x = f y → x = y

theorem legible (p : Policy) (low : loss 4 p ≤ 42) (h : Cover) :
    faithful (fun x => visible (p.write x) h) := by
  intro x y eq
  have a := replaceTrace p low h A x
  have b := replaceTrace p low h A y
  exact a.symm.trans ((congrArg (p.read (p.memory A) h) eq).trans b)

def fromThree (a b c v : View) : Event :=
  if v = a then A else if v = b then B else if v = c then C else D

theorem fresh (f : Event → View) (ok : faithful f) (x : Event) :
    fromThree (f A) (f B) (f C) (f x) = x := by
  have eq (u v : Event) : f u = f v ↔ u = v :=
    ⟨ok u v, congrArg f⟩
  unfold fromThree
  simp only [eq]
  obtain ⟨a,b⟩ := x
  cases a <;> cases b <;> decide

/- Given demos A and B, two conventions can exchange C and D while
   preserving perfect readability under every cover. -/
def swap (x : Event) : Event := (x.1, xor x.1 x.2)

theorem ambiguous (w : Event → Site)
    (ok : ∀ h, faithful (fun x => visible (w x) h)) :
    let alt := fun x => w (swap x)
    alt A = w A ∧ alt B = w B ∧ alt D = w C ∧ C ≠ D ∧
    ∀ h, faithful (fun x => visible (alt x) h) := by
  refine ⟨rfl,rfl,rfl,by decide,?_⟩
  intro h x y e
  have inv (z : Event) : swap (swap z) = z := by
    obtain ⟨a,b⟩ := z
    cases a <;> cases b <;> rfl
  exact (inv x).symm.trans ((congrArg swap (ok h (swap x) (swap y) e)).trans (inv y))

theorem full (f : Event → View) (ok : faithful f) (v : View) :
    ∃ x, f x = v := by
  by_cases a : f A = v
  · exact ⟨A,a⟩
  by_cases b : f B = v
  · exact ⟨B,b⟩
  by_cases c : f C = v
  · exact ⟨C,c⟩
  have ab : f A ≠ f B := fun e => (by decide : A ≠ B) (ok _ _ e)
  have ac : f A ≠ f C := fun e => (by decide : A ≠ C) (ok _ _ e)
  have bc : f B ≠ f C := fun e => (by decide : B ≠ C) (ok _ _ e)
  have one := balance (f A) (f B) (f C) v ⟨ab,ac,a,bc,b,c⟩
  have two := balance (f A) (f B) (f C) (f D)
    ⟨ab,ac,fun e => (by decide : A ≠ D) (ok _ _ e),bc,
     fun e => (by decide : B ≠ D) (ok _ _ e),fun e => (by decide : C ≠ D) (ok _ _ e)⟩
  have same (s t : Bool) (e : bitCost s = bitCost t) : s = t := by
    cases s <;> cases t <;> simp_all [bitCost]
  exact ⟨D, Prod.ext (same _ _ (by omega)) (same _ _ (by omega))⟩

theorem silentDamage (p : Policy) (low : loss 4 p ≤ 42) (h : Cover)
    (x : Event) (v : View) (changed : v ≠ visible (p.write x) h) :
    p.read (p.memory x) h v ≠ x := by
  obtain ⟨y,e⟩ := full _ (legible p low h) v
  intro returned
  have bad : y = x := (replaceTrace p low h x y).symm.trans
    ((congrArg (p.read (p.memory x) h) e).trans returned)
  exact changed (e.symm.trans (congrArg (fun z => visible (p.write z) h) bad))

#print axioms legible
#print axioms fresh
#print axioms ambiguous
#print axioms silentDamage
end Writing
