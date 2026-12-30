import Std

namespace Transport

/- Transport a claim by reading the source state corresponding to a
   target state. The inverse laws are essential for the loop criterion. -/
structure Route (X Y : Type) where
  forward : X → Y
  back : Y → X
  leftInv : ∀ x, back (forward x) = x
  rightInv : ∀ y, forward (back y) = y

theorem paths_iff_loops {X Y I V : Type} (f : I → Route X Y) (p : X → V) :
    (∀ i j y, p ((f i).back y) = p ((f j).back y)) ↔
    (∀ i j x, p x = p ((f j).back ((f i).forward x))) := by
  constructor
  · intro h i j x
    simpa only [(f i).leftInv] using h i j ((f i).forward x)
  · intro h i j y
    simpa only [(f i).rightInv] using h i j ((f i).back y)

/- The largest set of states inside a proposed truth set that is
   constant across every required equality. Edges may already include
   future interventions. Transitive closure matters for mixed routes. -/
inductive Linked {X : Type} (edge : X → X → Prop) : X → X → Prop
  | refl (x) : Linked edge x x
  | step {x y} : edge x y → Linked edge x y
  | rev {x y} : Linked edge x y → Linked edge y x
  | join {x y z} : Linked edge x y → Linked edge y z → Linked edge x z

def Core {X : Type} (edge : X → X → Prop) (p : X → Prop) (x : X) :=
  ∀ y, Linked edge x y → p y

def Stable {X : Type} (edge : X → X → Prop) (p : X → Prop) :=
  ∀ x y, edge x y → (p x ↔ p y)

theorem maximal_core {X : Type} (e : X → X → Prop) (p : X → Prop) :
    Stable e (Core e p) ∧ (∀ x, Core e p x → p x) ∧
    ∀ q, Stable e q → (∀ x, q x → p x) → ∀ x, q x → Core e p x := by
  refine ⟨?_, fun x h => h x (.refl x), ?_⟩
  · intro x y h
    exact ⟨fun a z l => a z (.join (.step h) l),
           fun a z l => a z (.join (.rev (.step h)) l)⟩
  · intro q stable sub x hx y l
    apply sub
    suffices h : q x ↔ q y from h.mp hx
    clear hx
    induction l with
    | refl => exact Iff.rfl
    | step h => exact stable _ _ h
    | rev _ ih => exact ih.symm
    | join _ _ a b => exact a.trans b

/- The first three coordinates are mobile. The fourth is fixed. -/
abbrev S := Bool × Bool × Bool × Bool
inductive Slot | a | b | c | d
inductive Loop | abc | acb | bac | bca | cab | cba
open Slot Loop

def move (r : Loop) (s : S) : S :=
  let (x,y,z,d₀) := s
  match r with
  | abc => (x,y,z,d₀)
  | acb => (x,z,y,d₀)
  | bac => (y,x,z,d₀)
  | bca => (z,x,y,d₀)
  | cab => (y,z,x,d₀)
  | cba => (z,y,x,d₀)

def rename (r : Loop) (i : Slot) : Slot :=
  match r, i with
  | _, d => d
  | abc, i => i
  | acb, a => a | acb, b => c | acb, c => b
  | bac, a => b | bac, b => a | bac, c => c
  | bca, a => b | bca, b => c | bca, c => a
  | cab, a => c | cab, b => a | cab, c => b
  | cba, a => c | cba, b => b | cba, c => a

abbrev Event := Slot × Bool

def put (s : S) (e : Event) : S :=
  let (x,y,z,w) := s
  match e.1 with
  | a => (e.2,y,z,w)
  | b => (x,e.2,z,w)
  | c => (x,y,e.2,w)
  | d => (x,y,z,e.2)

def relabel (r : Loop) (e : Event) : Event := (rename r e.1, e.2)

theorem commute (r : Loop) (s : S) (es : List Event) :
    (es.map (relabel r)).foldl put (move r s) = move r (es.foldl put s) := by
  induction es generalizing s with
  | nil => rfl
  | cons e es ih =>
    have h : put (move r s) (relabel r e) = move r (put s e) := by
      obtain ⟨i,v⟩ := e
      cases i <;> cases r <;> rfl
    simp only [List.map_cons, List.foldl_cons, h, ih]

variable (P : S → Prop)

def Today := ∀ (s : S) r, P s ↔ P (move r s)

def Translated := ∀ (s : S) r (es : List Event),
  P (es.foldl put s) ↔ P ((es.map (relabel r)).foldl put (move r s))

theorem translated_iff : Translated P ↔ Today P := by
  constructor
  · exact fun h s r => h s r []
  · intro h s r es
    rw [commute]
    exact h _ _

def count (s : S) := s.1.toNat + s.2.1.toNat + s.2.2.1.toNat
def anchor (s : S) := s.2.2.2
def active (s : S) := s.1 || s.2.1 || s.2.2.1

def sorted (n : Nat) (w : Bool) : S := (decide (n ≥ 1), decide (n ≥ 2), decide (n ≥ 3), w)

theorem normal (s : S) : ∃ r, move r s = sorted (count s) (anchor s) := by
  obtain ⟨x,y,z,w⟩ := s
  cases x <;> cases y <;> cases z <;>
    first | exact ⟨abc, rfl⟩ | exact ⟨bca, rfl⟩ | exact ⟨cab, rfl⟩

theorem today_iff :
    Today P ↔ ∀ s t, count s = count t → anchor s = anchor t → (P s ↔ P t) := by
  constructor
  · intro h s t hc hd
    obtain ⟨i, hi⟩ := normal s
    obtain ⟨j, hj⟩ := normal t
    have eq : move i s = move j t := by rw [hi, hj, hc, hd]
    exact (h s i).trans (eq ▸ (h t j).symm : P (move i s) ↔ P t)
  · intro h s r
    apply h
    · obtain ⟨x,y,z,w⟩ := s
      cases r <;> simp [count, move, Nat.add_assoc, Nat.add_comm, Nat.add_left_comm]
    · cases r <;> rfl

def add (s : S) (i : Slot) := put s (i, true)
def Adds := ∀ s r (is : List Slot), P (is.foldl add s) ↔ P (is.foldl add (move r s))
def Writes := ∀ s r (es : List Event), P (es.foldl put s) ↔ P (es.foldl put (move r s))

def One := Today P ∧ ∀ s r i, P (add s i) ↔ P (add (move r s) i)

def representative (s : S) : S := (active s, false, false, anchor s)

theorem one_normal (h : One P) (s : S) : P s ↔ P (representative s) := by
  obtain ⟨r, hr⟩ := normal s
  refine (h.1 s r).trans ?_
  rw [hr]
  obtain ⟨x,y,z,w⟩ := s
  have first : P (true,false,false,w) ↔ P (true,true,false,w) :=
    h.2 (true,false,false,w) bac a
  have second : P (true,true,false,w) ↔ P (true,true,true,w) :=
    h.2 (true,true,false,w) acb b
  cases x <;> cases y <;> cases z <;>
    first | exact Iff.rfl | exact first.symm | exact (first.trans second).symm

theorem adds_one : Adds P → One P :=
  fun h => ⟨fun s r => h s r [], fun s r i => h s r [i]⟩

theorem preserves_add (s t : S) (is : List Slot)
    (ha : active s = active t) (hd : anchor s = anchor t) :
    active (is.foldl add s) = active (is.foldl add t) ∧
    anchor (is.foldl add s) = anchor (is.foldl add t) := by
  induction is generalizing s t with
  | nil => exact ⟨ha, hd⟩
  | cons i is ih =>
    apply ih
    · cases i <;> simp [active, add, put] <;> exact ha
    · cases i <;> first | exact hd | rfl

theorem adds_iff :
    Adds P ↔ ∀ s t, active s = active t → anchor s = anchor t → (P s ↔ P t) := by
  constructor
  · intro h s t ha hd
    have eq : representative s = representative t := by simp only [representative, ha, hd]
    have hs := one_normal P (adds_one P h) s
    rw [eq] at hs
    exact hs.trans (one_normal P (adds_one P h) t).symm
  · intro h s r is
    have ha : active s = active (move r s) := by
      obtain ⟨x,y,z,w⟩ := s
      cases x <;> cases y <;> cases z <;> cases r <;> rfl
    obtain ⟨a₀,d₀⟩ := preserves_add s (move r s) is ha (by cases r <;> rfl)
    exact h _ _ a₀ d₀

theorem one_iff_adds : One P ↔ Adds P := by
  refine ⟨?_, adds_one P⟩
  intro h
  apply (adds_iff P).mpr
  intro s t ha hd
  have hs := one_normal P h s
  have eq : representative s = representative t := by simp only [representative, ha, hd]
  rw [eq] at hs
  exact hs.trans (one_normal P h t).symm

theorem write_normal (h : Writes P) (s : S) :
    P s ↔ P (false,false,false,anchor s) := by
  have o : One P := ⟨fun x r => h x r [], fun x r i => h x r [(i,true)]⟩
  refine (one_normal P o s).trans ?_
  unfold representative
  cases active s
  · exact Iff.rfl
  · exact h (true,false,false,anchor s) bac [(b,false)]

theorem writes_iff :
    Writes P ↔ ∀ s t, anchor s = anchor t → (P s ↔ P t) := by
  constructor
  · intro h s t hd
    have hs := write_normal P h s
    rw [hd] at hs
    exact hs.trans (write_normal P h t).symm
  · intro h s r es
    apply h
    suffices eq : ∀ x y, anchor x = anchor y →
        anchor (es.foldl put x) = anchor (es.foldl put y) from
      eq _ _ (by cases r <;> rfl)
    induction es with
    | nil => exact fun _ _ hu => hu
    | cons e es ih =>
      intro x y he
      apply ih
      obtain ⟨i,v⟩ := e
      cases i <;> first | exact he | rfl

def full (s : S) := s.1 && s.2.1 && s.2.2.1
def initial : S := (true,false,false,false)

theorem hidden :
    full initial = full (move bac initial) ∧
    (∀ i, full (add initial i) = full (add (move bac initial) i)) ∧
    full ([a,c].foldl add initial) ≠ full ([a,c].foldl add (move bac initial)) := by
  exact ⟨rfl, fun i => by cases i <;> rfl, by decide⟩

-- Which parts of a premise survive, and what can they still imply?
theorem some_survives : Adds (fun s => active s = true) ∧
    ¬ Writes (fun s => active s = true) := by
  constructor
  · exact (adds_iff _).mpr fun _ _ ha _ => by rw [ha]
  · intro h
    have wrong : active (false,false,false,false) = true :=
      ((writes_iff _).mp h initial (false,false,false,false) rfl).mp rfl
    contradiction

theorem anchor_survives : Writes (fun s => anchor s = true) :=
  (writes_iff _).mpr fun _ _ hd => by rw [hd]

theorem all_today : Today (fun s => full s = true) := by
  intro s r
  obtain ⟨x,y,z,w⟩ := s
  cases x <;> cases y <;> cases z <;> cases r <;> exact Iff.rfl

theorem all_separates : ¬ Adds (fun s => full s = true) := by
  intro h
  have wrong : full ([a,c].foldl add initial) = true :=
    (h initial bac [a,c]).mpr rfl
  contradiction

-- The strongest invariant consequence of A being present is some slot
-- among A,B,C being present. It also survives common additions.
theorem strongest_consequence (invariant : Today P)
    (from_a : ∀ s, s.1 = true → P s) : ∀ s, active s = true → P s := by
  intro s hs
  obtain ⟨r, hr⟩ := normal s
  apply (invariant s r).mpr
  apply from_a
  rw [hr]
  obtain ⟨x,y,z,w⟩ := s
  cases x <;> cases y <;> cases z <;> first | rfl | contradiction

end Transport
