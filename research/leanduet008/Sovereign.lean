import Std

/- LeanDuet VIII. Types are independent possibilities, not random variables.
   Both parties know the protocol, their own type and the complete exchange. -/
namespace Sovereign
abbrev X := Fin 4
abbrev Task (Z : Type) := X → X → Z

variable {Z M : Type}
def Twins (s : X → M) := ∀ x, ∃ a, a ≠ x ∧ s a = s x
def Variety (s : X → M) := ∃ x y, s x ≠ s y
def flip (f : Task Z) : Task Z := fun y x => f x y
def Rows (f : Task Z) := Twins f
def Cols (f : Task Z) := Rows (flip f)
def Amb (f : Task Z) := (∀ x, Twins (f x)) ∧ (∀ y, Twins (flip f y))

-- With four possibilities, a nonconstant disclosure with no singleton
-- answer pairs every input with exactly one other input.
private theorem last_two (x a b i j : X)
    (ax : a ≠ x) (bx : b ≠ x) (ba : b ≠ a)
    (ix : i ≠ x) (ia : i ≠ a) (ib : i ≠ b)
    (jx : j ≠ x) (ja : j ≠ a) (jb : j ≠ b) : i = j := by
  unfold X at *; omega

theorem unique_peer {s : X → M} (tw : Twins s) (varies : Variety s)
    {x a b : X} (ax : a ≠ x) (bx : b ≠ x)
    (ea : s a = s x) (eb : s b = s x) : b = a := by
  apply Classical.byContradiction; intro ba
  obtain ⟨u,v,uv⟩ := varies
  have ex : ∃ i, s i ≠ s x := by
    by_cases h : s u = s x
    · exact ⟨v,fun e => uv (h.trans e.symm)⟩
    · exact ⟨u,h⟩
  obtain ⟨i,hi⟩ := ex
  obtain ⟨j,ji,hj⟩ := tw i
  have out (k : X) (h : s k ≠ s x) : k ≠ x ∧ k ≠ a ∧ k ≠ b :=
    ⟨fun e => h (congrArg s e), fun e => h ((congrArg s e).trans ea),
      fun e => h ((congrArg s e).trans eb)⟩
  obtain ⟨ix,ia,ib⟩ := out i hi
  obtain ⟨jx,ja,jb⟩ := out j (fun e => hi (hj.symm.trans e))
  exact ji (last_two x a b j i ax bx ba jx ja jb ix ia ib)

-- Finite conversational trees. Message alphabets may vary by node.
-- A continuation sees the previous message. Its closures encode the prefix.
inductive Talk (Z : Type) : Type 1 where
  | done : Z → Talk Z
  | left {A : Type} : (X → A) → (A → Talk Z) → Talk Z
  | right {A : Type} : (X → A) → (A → Talk Z) → Talk Z

namespace Talk

def result : Talk Z → Task Z
  | done z => fun _ _ => z
  | left s k => fun x y => (k (s x)).result x y
  | right s k => fun x y => (k (s y)).result x y

-- Same leaf by the same messages, even if other leaves return the same result.
def same : Talk Z → X → X → X → X → Prop
  | done _, _, _, _, _ => True
  | left s k, x,y,a,b => s a = s x ∧ (k (s x)).same x y a b
  | right s k, x,y,a,b => s b = s y ∧ (k (s y)).same x y a b

def Safe (t : Talk Z) :=
  (∀ x y, ∃ a, a ≠ x ∧ t.same x y a y) ∧
  (∀ x y, ∃ b, b ≠ y ∧ t.same x y x b)

theorem correct {t : Talk Z} {x y a b : X} (e : t.same x y a b) :
    t.result a b = t.result x y := by
  induction t with
  | done => rfl
  | left s k ih =>
    simp only [same] at e
    simp only [result,e.1]
    exact ih _ e.2
  | right s k ih =>
    simp only [same] at e
    simp only [result,e.1]
    exact ih _ e.2

theorem answer {t : Talk Z} (h : t.Safe) : Amb t.result := by
  constructor
  · intro x y
    obtain ⟨b,d,e⟩ := h.2 x y
    exact ⟨b,d,correct e⟩
  · intro y x
    obtain ⟨a,d,e⟩ := h.1 x y
    exact ⟨a,d,correct e⟩

end Talk

-- Every first informative message pins a single peer independently of
-- the other party's input. Later messages cannot undo a singleton.
theorem forces {s : X → M} {f : Task Z} (v : Variety s)
    (partners : ∀ x y, ∃ a, a ≠ x ∧ s a = s x ∧ f a y = f x y) : Rows f := by
  have h : Twins s := by
    intro x
    obtain ⟨a,d,e,_⟩ := partners x 0
    exact ⟨a,d,e⟩
  intro x
  obtain ⟨a,ax,e⟩ := h x
  refine ⟨a,ax,funext fun y => ?_⟩
  obtain ⟨b,bx,t,u⟩ := partners x y
  rwa [← unique_peer h v ax bx e t]

open Talk

theorem first_message {t : Talk Z} (safe : t.Safe) :
    Rows t.result ∨ Cols t.result := by
  induction t with
  | done z =>
    left
    intro x
    exact ⟨if x = 0 then 1 else 0, by split <;> rename_i h; subst x; decide; exact Ne.symm h, rfl⟩
  | left s k ih =>
    by_cases h : Variety s
    · left
      apply forces h
      intro x y
      obtain ⟨a,d,e⟩ := safe.1 x y
      exact ⟨a,d,(show _ ∧ _ from e).1,correct e⟩
    · have c (x : X) : s x = s 0 := by
        apply Classical.byContradiction; intro ne
        exact h ⟨x,0,ne⟩
      have se : s = fun _ => s 0 := funext c
      generalize hz : s 0 = z at se
      rw [se] at safe ⊢
      exact ih z ⟨fun x y => by
        obtain ⟨a,d,e⟩ := safe.1 x y
        exact ⟨a,d,(show _ ∧ _ from e).2⟩, fun x y => by
        obtain ⟨a,d,e⟩ := safe.2 x y
        exact ⟨a,d,(show _ ∧ _ from e).2⟩⟩
  | right s k ih =>
    by_cases h : Variety s
    · right
      apply forces h
      intro y x
      obtain ⟨b,d,e⟩ := safe.2 x y
      exact ⟨b,d,(show _ ∧ _ from e).1,correct e⟩
    · have c (y : X) : s y = s 0 := by
        apply Classical.byContradiction; intro ne
        exact h ⟨y,0,ne⟩
      have se : s = fun _ => s 0 := funext c
      generalize hz : s 0 = z at se
      rw [se] at safe ⊢
      exact ih z ⟨fun x y => by
        obtain ⟨a,d,e⟩ := safe.1 x y
        exact ⟨a,d,(show _ ∧ _ from e).2⟩, fun x y => by
        obtain ⟨a,d,e⟩ := safe.2 x y
        exact ⟨a,d,(show _ ∧ _ from e).2⟩⟩

def Feasible (f : Task Z) := ∃ t : Talk Z, t.Safe ∧ t.result = f

-- Send a response profile, then the answer on the selected profile.
-- A profile is a message label. This need not transmit a literal table.
def leftFirst (f : Task Z) : Talk Z := left f (fun row => right row done)
def rightFirst (f : Task Z) : Talk Z := right (flip f) (fun col => left col done)

theorem left_works {f : Task Z} (r : Rows f) (h : Amb f) : (leftFirst f).Safe := by
  constructor
  · intro x y
    obtain ⟨a,d,e⟩ := r x
    exact ⟨a,d,e,rfl,True.intro⟩
  · intro x y
    obtain ⟨b,d,e⟩ := h.1 x y
    exact ⟨b,d,rfl,e,True.intro⟩

theorem right_works {f : Task Z} (r : Cols f) (h : Amb f) : (rightFirst f).Safe := by
  constructor
  · intro x y
    obtain ⟨a,d,e⟩ := h.2 y x
    exact ⟨a,d,rfl,e,True.intro⟩
  · intro x y
    obtain ⟨b,d,e⟩ := r y
    exact ⟨b,d,e,rfl,True.intro⟩

theorem dialogue (f : Task Z) :
    Feasible f ↔ Amb f ∧ (Rows f ∨ Cols f) := by
  constructor
  · rintro ⟨t,h,rfl⟩
    exact ⟨answer h,first_message h⟩
  · rintro ⟨h,r|c⟩
    · exact ⟨leftFirst f,left_works r h,rfl⟩
    · exact ⟨rightFirst f,right_works c h,rfl⟩

def Fixed (f : Task Z) :=
  ∃ (A B : Type) (s : X → A) (u : X → B) (decode : A → B → Z),
    Twins s ∧ Twins u ∧ ∀ x y, decode (s x) (u y) = f x y

-- No requirement to agree a priori on a representative of a class.
theorem simultaneous (f : Task Z) : Fixed f ↔ Rows f ∧ Cols f := by
  constructor
  · rintro ⟨A,B,s,u,d,l,r,h⟩
    constructor
    · intro x
      obtain ⟨a,ne,e⟩ := l x
      exact ⟨a,ne,funext fun y => by rw [← h,← h,e]⟩
    · intro y
      obtain ⟨b,ne,e⟩ := r y
      exact ⟨b,ne,funext fun x => by unfold flip; rw [← h,← h,e]⟩
  · rintro ⟨l,r⟩
    classical
    let rep (row : X → Z) := if ex : ∃ x, f x = row then Classical.choose ex else 0
    refine ⟨X → Z,X → Z,f,flip f,fun row col => col (rep row),l,r,?_⟩
    intro x y
    have ex : ∃ a, f a = f x := ⟨x,rfl⟩
    have e : f (rep (f x)) = f x := by
      simp only [rep,dif_pos ex]
      exact Classical.choose_spec ex
    exact congrFun e y

-- For a whole menu, computing its answer vector is equivalent to using
-- one fixed conversation followed by any number of read-only queries.
variable {I : Type}
def bundle (f : I → Task Z) : Task (I → Z) := fun x y i => f i x y
def Supports (f : I → Task Z) :=
  ∃ (A : Type) (t : Talk A) (read : I → A → Z),
    t.Safe ∧ ∀ i x y, read i (t.result x y) = f i x y

def Talk.map {A B : Type} (g : A → B) : Talk A → Talk B
  | done a => done (g a)
  | left s k => left s (fun m => (k m).map g)
  | right s k => right s (fun m => (k m).map g)

theorem map_same {A B : Type} (g : A → B) (t : Talk A) (x y a b : X) :
    (t.map g).same x y a b ↔ t.same x y a b := by
  induction t with
  | done => rfl
  | left s k ih => simp only [Talk.map,same,ih]
  | right s k ih => simp only [Talk.map,same,ih]

theorem map_value {A B : Type} (g : A → B) (t : Talk A) (x y : X) :
    (t.map g).result x y = g (t.result x y) := by
  induction t with
  | done => rfl
  | left s k ih => exact ih (s x)
  | right s k ih => exact ih (s y)

theorem joint (f : I → Task Z) : Supports f ↔ Feasible (bundle f) := by
  constructor
  · rintro ⟨A,t,d,h,r⟩
    let g := fun a i => d i a
    refine ⟨t.map g,?_,?_⟩
    · simpa only [Safe,map_same] using h
    · funext x y i
      rw [map_value]
      exact r i x y
  · rintro ⟨t,h,e⟩
    exact ⟨I → Z,t,fun i z => z i,h,fun i x y => by rw [e]; rfl⟩

/- Supplement. Pairwise compatibility of a menu implies joint feasibility.
   Together means the two labels have a common alternative at each type. -/
section Menus
variable {A B C : Type}
def Together (s : X → A) (t : X → B) :=
  ∀ x, ∃ a, a ≠ x ∧ s a = s x ∧ t a = t x

theorem Together.swap {s : X → A} {t : X → B} (h : Together s t) : Together t s := by
  intro x
  obtain ⟨a,d,e,g⟩ := h x
  exact ⟨a,d,g,e⟩

theorem Together.leftTwins {s : X → A} {t : X → B} (h : Together s t) : Twins s := by
  intro x
  obtain ⟨a,d,e,_⟩ := h x
  exact ⟨a,d,e⟩

theorem Together.carry {s : X → A} {t : X → B} (h : Together s t) (v : Variety s)
    {x a : X} (d : a ≠ x) (e : s a = s x) : t a = t x := by
  obtain ⟨b,db,eb,g⟩ := h x
  rwa [← unique_peer h.leftTwins v d db e eb]

theorem Together.link {s : X → A} {t : X → B} {u : X → C}
    (l : Together s t) (v : Variety t) (r : Together t u) : Together s u := by
  intro x
  obtain ⟨a,d,e,g⟩ := l x
  exact ⟨a,d,e,r.carry v d g⟩

theorem gather (s : I → X → A) (h : ∀ i j, Together (s i) (s j)) :
    Twins (fun x i => s i x) := by
  intro x
  by_cases hv : ∃ i, Variety (s i)
  · obtain ⟨i,v⟩ := hv
    obtain ⟨a,d,e⟩ := (h i i).leftTwins x
    exact ⟨a,d,funext fun j => (h i j).carry v d e⟩
  · let a : X := if x = 0 then 1 else 0
    have d : a ≠ x := by unfold a; split <;> rename_i e; subst x; decide; exact Ne.symm e
    exact ⟨a,d,funext fun i => Classical.byContradiction fun ne => hv ⟨i,a,x,ne⟩⟩

def two (f : Task A) (g : Task B) : Task (A × B) := fun x y => (f x y,g x y)

theorem pair_rows {f : Task A} {g : Task B} (h : Rows (two f g)) : Together f g := by
  intro x
  obtain ⟨a,d,e⟩ := h x
  exact ⟨a,d,funext fun y => congrArg Prod.fst (congrFun e y),
    funext fun y => congrArg Prod.snd (congrFun e y)⟩

theorem pair_lines {f : Task A} {g : Task B} (h : Amb (two f g)) (x : X) :
    Together (f x) (g x) := by
  intro y
  obtain ⟨b,d,e⟩ := h.1 x y
  exact ⟨b,d,congrArg Prod.fst e,congrArg Prod.snd e⟩

-- If two feasible tasks disagree about row partners, each must depend on
-- the column input. Otherwise a varying column pins a common row partner.
theorem crossing {f : Task A} {g : Task B} (h : Amb (two f g))
    (v : Variety f) (conflict : ¬ Together f g) : Variety (flip f) := by
  apply Classical.byContradiction
  intro c
  have flat (x y : X) : f x y = f x 0 :=
    congrFun (show flip f y = flip f 0 from
      Classical.byContradiction fun ne => c ⟨y,0,ne⟩) x
  apply conflict
  intro x
  obtain ⟨a,d,e⟩ := h.2 0 x
  have l : f a = f x := funext fun y =>
    (flat a y).trans ((congrArg Prod.fst e).trans (flat x y).symm)
  refine ⟨a,d,l,funext fun y => ?_⟩
  have vy : Variety (flip f y) := by
    obtain ⟨u,w,n⟩ := v
    exact ⟨u,w,fun eq => n (funext fun t => by
      change f u y = f w y at eq
      rw [flat u t,flat w t,← flat u y,← flat w y,eq])⟩
  have line : Together (flip f y) (flip g y) :=
    pair_lines (f := flip f) (g := flip g) ⟨h.2,h.1⟩ y
  exact line.carry vy d (congrFun l y)

theorem clash_pair {f : I → Task Z} (bad : ¬ Rows (bundle f)) :
    ∃ i j, Variety (f i) ∧ Variety (f j) ∧ ¬ Together (f i) (f j) := by
  apply Classical.byContradiction
  intro no
  have all (i : I) : Twins (f i) := by
    by_cases v : Variety (f i)
    · have same : Together (f i) (f i) :=
        Classical.byContradiction fun n => no ⟨i,i,v,v,n⟩
      exact same.leftTwins
    · intro x
      let a : X := if x = 0 then 1 else 0
      have d : a ≠ x := by unfold a; split <;> rename_i e; subst x; decide; exact Ne.symm e
      exact ⟨a,d,Classical.byContradiction fun ne => v ⟨a,x,ne⟩⟩
  have pair (i j : I) : Together (f i) (f j) := by
    by_cases vi : Variety (f i)
    · by_cases vj : Variety (f j)
      · exact Classical.byContradiction fun ne => no ⟨i,j,vi,vj,ne⟩
      · intro x
        obtain ⟨a,d,e⟩ := all i x
        exact ⟨a,d,e,Classical.byContradiction fun ne => vj ⟨a,x,ne⟩⟩
    · intro x
      obtain ⟨a,d,e⟩ := all j x
      exact ⟨a,d,Classical.byContradiction (fun ne => vi ⟨a,x,ne⟩),e⟩
  apply bad
  intro x
  obtain ⟨a,d,e⟩ := gather f pair x
  exact ⟨a,d,funext fun y => funext fun i => congrFun (congrFun e i) y⟩

theorem menu (f : I → Task Z) :
    Supports f ↔ ∀ i j, Feasible (two (f i) (f j)) := by
  rw [joint]
  constructor
  · rintro ⟨t,h,e⟩ i j
    let g := fun z : I → Z => (z i,z j)
    refine ⟨t.map g,?_,?_⟩
    · simpa only [Safe,map_same] using h
    · funext x y
      rw [map_value,e]
      rfl
  intro good
  have amb (i j : I) := ((dialogue _).mp (good i j)).1
  have pick (i j : I) : Together (f i) (f j) ∨ Together (flip (f i)) (flip (f j)) := by
    rcases ((dialogue _).mp (good i j)).2 with l|r
    · exact .inl (pair_rows l)
    · exact .inr (pair_rows (f := flip (f i)) (g := flip (f j)) r)
  apply (dialogue _).mpr
  constructor
  · constructor
    · exact fun x => gather (fun i => f i x) (fun i j => pair_lines (amb i j) x)
    · exact fun y => gather (fun i => flip (f i) y) (fun i j =>
        pair_lines (f := flip (f i)) (g := flip (f j)) ⟨(amb i j).2,(amb i j).1⟩ y)
  by_cases r : Rows (bundle f)
  · exact .inl r
  right
  apply Classical.byContradiction
  intro c
  obtain ⟨i,j,vi,vj,ij⟩ := clash_pair r
  obtain ⟨k,l,vk,vl,kl⟩ := clash_pair (f := fun i => flip (f i)) c
  have ci := crossing (amb i j) vi ij
  have cj := crossing (amb j i) vj (fun h => ij h.swap)
  have cols := (pick i j).resolve_left ij
  have pin (a : I) (va : Variety (f a)) : Together (flip (f i)) (flip (f a)) := by
    rcases pick i a with ia|ia
    · rcases pick a j with aj|aj
      · exact False.elim (ij (ia.link va aj))
      · exact cols.link cj aj.swap
    · exact ia
  have horiz (a b : I) (v : Variety (flip (f a)))
      (n : ¬ Together (flip (f a)) (flip (f b))) : Variety (f a) :=
    crossing (f := flip (f a)) (g := flip (f b)) ⟨(amb a b).2,(amb a b).1⟩ v n
  exact kl ((pin k (horiz k l vk kl)).swap.link ci
    (pin l (horiz l k vl (fun h => kl h.swap))))
end Menus

namespace Cases
def high (x : X) : Bool := decide (x.val ≥ 2)
def low (y : X) : Bool := decide (y.val % 2 = 1)
def request : Task Bool := fun x y => if high x then high y else low y
def opposite : Task Bool := fun x y => if high x then low y else high y
def ring : Task Bool := fun x y => decide ((y.val + 4 - x.val) % 4 < 2)

-- Expanding only four types keeps these examples in the kernel.
private theorem every (P : X → Prop) :
    (∀ x, P x) ↔ P 0 ∧ P 1 ∧ P 2 ∧ P 3 := by
  constructor
  · exact fun h => ⟨h 0,h 1,h 2,h 3⟩
  · rintro ⟨a,b,c,d⟩ x
    have e : x = 0 ∨ x = 1 ∨ x = 2 ∨ x = 3 := by unfold X at *; omega
    rcases e with rfl|rfl|rfl|rfl <;> assumption

private theorem some4 (P : X → Prop) :
    (∃ x, P x) ↔ P 0 ∨ P 1 ∨ P 2 ∨ P 3 := by
  constructor
  · rintro ⟨x,h⟩
    have e : x = 0 ∨ x = 1 ∨ x = 2 ∨ x = 3 := by unfold X at *; omega
    rcases e with rfl|rfl|rfl|rfl <;> simp [h]
  · rintro (h|h|h|h)
    · exact ⟨0,h⟩
    · exact ⟨1,h⟩
    · exact ⟨2,h⟩
    · exact ⟨3,h⟩

local instance (P : X → Prop) [∀ x, Decidable (P x)] : Decidable (∀ x, P x) :=
  decidable_of_iff _ (every P).symm
local instance (P : X → Prop) [∀ x, Decidable (P x)] : Decidable (∃ x, P x) :=
  decidable_of_iff _ (some4 P).symm

local macro "table_check" : tactic => `(tactic| (
  try simp only [Rows, Cols, Amb, Twins, flip, funext_iff]
  all_goals decide))

theorem selector : Feasible request ∧ ¬ Fixed request := by
  rw [dialogue,simultaneous]
  table_check

theorem reverse_selector : Feasible opposite := by
  rw [dialogue]
  table_check

theorem output_gap : Amb ring ∧ ¬ Feasible ring := by
  rw [dialogue]
  table_check

theorem paired_answers_reconstruct (x y b : X)
    (e : two request opposite x y = two request opposite x b) : y = b := by
  revert x y b
  table_check

theorem opposite_impossible : ¬ Feasible (two request opposite) := by
  intro h
  obtain ⟨b,ne,e⟩ := ((dialogue _).mp h).1.1 0 0
  exact ne (paired_answers_reconstruct 0 b 0 e)

-- Even two implementations of the SAME task can disagree about what
-- to omit. The task depends on both sides, but one branch is constant.
def gate : Task Bool := fun x y => high x && high y
def record (extra : Bool) : Task (Bool × Bool) := fun x y =>
  (high x, if high x || !extra then high y else low y)

theorem individually (extra : Bool) :
    Amb (record extra) ∧ ∀ x y,
    ((record extra x y).1 && (record extra x y).2) = gate x y := by
  cases extra <;> table_check

theorem unsafe_replay : ¬ Amb (two (record false) (record true)) := by
  intro h
  obtain ⟨b,d,e⟩ := h.1 0 0
  have unique : ∀ a : X, two (record false) (record true) 0 a =
      two (record false) (record true) 0 0 → a = 0 := by table_check
  exact d (unique b e)

-- Boundary of the menu theorem. Two three-bit inputs, one equality task
-- per coordinate. Two questions leave an unasked bit on each side.
inductive Which | first | second | third deriving DecidableEq
abbrev World := Which → Bool
open Which

theorem omitted (i j : Which) : ∃ k, k ≠ i ∧ k ≠ j := by
  cases i <;> cases j
  all_goals first | exact ⟨first, by decide⟩ | exact ⟨second, by decide⟩ | exact ⟨third, by decide⟩

def tell (i j : Which) (x : World) := (x i,x j)
def matchesAt (i : Which) (x y : World) := x i == y i

theorem pair_opaque (i j : Which) (x : World) :
    ∃ a, a ≠ x ∧ tell i j a = tell i j x := by
  obtain ⟨k,ki,kj⟩ := omitted i j
  let a : World := fun u => if u = k then !(x u) else x u
  refine ⟨a,?_,?_⟩
  · intro e
    have h := congrFun e k
    simp [a] at h
  · simp [tell,a,Ne.symm ki,Ne.symm kj]

theorem pair_answers (i j : Which) (x y : World) :
    ((tell i j x).1 == (tell i j y).1, (tell i j x).2 == (tell i j y).2) =
    (matchesAt i x y,matchesAt j x y) := rfl

theorem three_expose (x y b : World)
    (h : ∀ i, matchesAt i x y = matchesAt i x b) : y = b := by
  funext i
  have e := h i
  unfold matchesAt at e
  have inj : ∀ u v w : Bool, (u == v) = (u == w) → v = w := by decide
  exact inj _ _ _ e

end Cases
end Sovereign

#print axioms Sovereign.unique_peer
#print axioms Sovereign.Talk.correct
#print axioms Sovereign.Talk.answer
#print axioms Sovereign.forces
#print axioms Sovereign.first_message
#print axioms Sovereign.left_works
#print axioms Sovereign.right_works
#print axioms Sovereign.dialogue
#print axioms Sovereign.simultaneous
#print axioms Sovereign.map_same
#print axioms Sovereign.map_value
#print axioms Sovereign.joint
#print axioms Sovereign.Together.carry
#print axioms Sovereign.Together.link
#print axioms Sovereign.gather
#print axioms Sovereign.crossing
#print axioms Sovereign.clash_pair
#print axioms Sovereign.menu
#print axioms Sovereign.Cases.selector
#print axioms Sovereign.Cases.reverse_selector
#print axioms Sovereign.Cases.output_gap
#print axioms Sovereign.Cases.paired_answers_reconstruct
#print axioms Sovereign.Cases.opposite_impossible
#print axioms Sovereign.Cases.individually
#print axioms Sovereign.Cases.unsafe_replay
#print axioms Sovereign.Cases.pair_opaque
#print axioms Sovereign.Cases.pair_answers
#print axioms Sovereign.Cases.three_expose
